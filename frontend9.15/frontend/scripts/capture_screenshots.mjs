/*
scripts/capture_screenshots.mjs
把 HIS 药品管理系统的关键页面逐页截图，供 README / 答辩材料 / 验收留档使用。

为什么需要它：
    验收与 README 演示图要求有真实系统截图，手工截图容易漏页、也难复现。
    本脚本用 headless Chrome（puppeteer-core）跑一遍，页面数据来自真实后端 API（非 mock）。
    登录态由 ../scripts/gen_capture_token.py 生成的合法 JWT 注入 localStorage，
    从而绕开图形验证码（headless 无法可靠识别 4 位数字验证码），但页面数据仍是真实的。

前置：
    1. 后端在 127.0.0.1:8080 运行（python main.py）；
    2. 前端在 127.0.0.1:5173 运行（npm run dev 或 vite preview）；
    3. 先运行 Python 脚本生成 .capture_sessions.json（见下）；
    4. 本机装有 Chrome / Edge（路径见 CHROME_CANDIDATES）。

用法（在 frontend 目录）：
    node scripts/capture_screenshots.mjs
输出：../../docs/screenshots/*.png（仓库根的 docs/screenshots 目录）
*/

import { existsSync, readFileSync } from 'node:fs'
import { mkdir } from 'node:fs/promises'
import path from 'node:path'

import puppeteer from 'puppeteer-core'

const BASE = 'http://127.0.0.1:5174'
// 登录态 JSON：由 scripts/gen_capture_token.py 生成，放在仓库 scripts/ 目录
const SESSIONS_PATH = path.resolve(process.cwd(), '../../scripts/.capture_sessions.json')
// 前端目录是 frontend9.15/frontend，仓库根在上一层 frontend9.15 的上一层
const OUT_DIR = path.resolve(process.cwd(), '../../docs/screenshots')

// 本机可能的浏览器路径：优先 Chrome，退到 Edge（Windows 自带）。
const CHROME_CANDIDATES = [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
]

/**
 * 把登录态写进 localStorage（key 与 stores/auth.js 保持一致：token / user）。
 * 注入后 Pinia 的 isLoggedIn/menus 即可正常读取，路由守卫放行。
 */
async function applySession(page, session) {
  await page.evaluate((data) => {
    localStorage.setItem('token', data.token)
    localStorage.setItem('user', JSON.stringify(data.user))
  }, session)
}

/**
 * 打开某路径并截图：等网络空闲 + 渲染稳定，避免截到骨架屏。
 * 文件名即输出图片名，fullPage=true 截整页。
 */
async function shot(page, urlPath, fileName, fullPage = true) {
  await page.goto(`${BASE}${urlPath}`, { waitUntil: 'networkidle2' })
  await new Promise((resolve) => setTimeout(resolve, 1800))
  await page.screenshot({ path: path.join(OUT_DIR, fileName), fullPage })
  console.log('captured', fileName)
}

/** 主流程：先截登录页，再用药库管理员身份截全部业务页，最后用 admin 截系统管理页。 */
async function main() {
  await mkdir(OUT_DIR, { recursive: true })

  // 读取 Python 生成的登录态；缺失就明确报错，避免截出一堆未登录跳转页。
  if (!existsSync(SESSIONS_PATH)) {
    throw new Error(`未找到登录态文件 ${SESSIONS_PATH}，请先运行 scripts/gen_capture_token.py`)
  }
  const sessions = JSON.parse(readFileSync(SESSIONS_PATH, 'utf-8'))

  // 逐个探测浏览器路径，找不到就提前拦（headless 启动失败信息很难看懂）。
  const executablePath = CHROME_CANDIDATES.find((item) => existsSync(item))
  if (!executablePath) {
    throw new Error(`未找到 Chrome/Edge，请安装后重试：${CHROME_CANDIDATES.join(' 或 ')}`)
  }

  const browser = await puppeteer.launch({
    executablePath,
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--lang=zh-CN'],
  })
  const page = await browser.newPage()
  await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 })

  // 1) 登录页（无登录态）
  await page.goto(`${BASE}/login`, { waitUntil: 'networkidle2' })
  await new Promise((resolve) => setTimeout(resolve, 1000))
  await page.screenshot({ path: path.join(OUT_DIR, '01-login.png'), fullPage: false })
  console.log('captured 01-login.png')

  // 2) 药库管理员：菜单最全，覆盖药品/采购/库房/库存/工作台
  await applySession(page, sessions.wh_admin)
  await shot(page, '/', '02-dashboard.png')
  await shot(page, '/drugs', '03-drug-list.png')
  await shot(page, '/categories', '04-categories.png')
  await shot(page, '/warehouses', '05-warehouses.png')
  await shot(page, '/suppliers', '06-suppliers.png')
  await shot(page, '/purchase/plan', '07-purchase-plan.png')
  await shot(page, '/purchase/orders', '08-purchase-orders.png')
  await shot(page, '/purchase/inbound', '09-inbound.png')
  await shot(page, '/inventory/batches', '10-batches.png')
  await shot(page, '/inventory/alerts', '11-alerts.png')
  await shot(page, '/inventory/applies', '12-applies.png')

  // 3) 系统管理员：用户管理页
  await applySession(page, sessions.admin)
  await shot(page, '/users', '13-users.png')

  await browser.close()
}

main().catch((error) => {
  console.error('截图失败：', error)
  process.exitCode = 1
})
