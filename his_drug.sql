/*
 Navicat Premium Dump SQL

 Source Server         : zzkj
 Source Server Type    : MySQL
 Source Server Version : 80042 (8.0.42)
 Source Host           : localhost:3306
 Source Schema         : his_drug

 Target Server Type    : MySQL
 Target Server Version : 80042 (8.0.42)
 File Encoding         : 65001

 Date: 15/09/2026 11:48:40
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for audit_log
-- ----------------------------
DROP TABLE IF EXISTS `audit_log`;
CREATE TABLE `audit_log`  (
  `log_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `action` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `module` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `content` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `ip` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`log_id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 94 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of audit_log
-- ----------------------------
INSERT INTO `audit_log` VALUES (1, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-10 16:03:35');
INSERT INTO `audit_log` VALUES (2, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-10 16:04:07');
INSERT INTO `audit_log` VALUES (3, 1, 'admin', '新增', '用户管理', '创建用户 weo（药学部主任）', '127.0.0.1', '2026-09-10 16:05:25');
INSERT INTO `audit_log` VALUES (4, 1, 'admin', '登出', '认证', '用户 admin 登出', '127.0.0.1', '2026-09-10 16:05:54');
INSERT INTO `audit_log` VALUES (5, 2, 'weo', '登录', '认证', '用户 weo 登录成功', '127.0.0.1', '2026-09-10 16:06:09');
INSERT INTO `audit_log` VALUES (6, 2, 'weo', '登出', '认证', '用户 weo 登出', '127.0.0.1', '2026-09-10 16:25:47');
INSERT INTO `audit_log` VALUES (7, 2, 'weo', '登录', '认证', '用户 weo 登录成功', '127.0.0.1', '2026-09-10 16:29:35');
INSERT INTO `audit_log` VALUES (8, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-10 16:38:16');
INSERT INTO `audit_log` VALUES (9, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-10 16:42:01');
INSERT INTO `audit_log` VALUES (10, 1, 'admin', '登出', '认证', '用户 admin 登出', '127.0.0.1', '2026-09-10 16:43:15');
INSERT INTO `audit_log` VALUES (11, 2, 'weo', '登录', '认证', '用户 weo 登录成功', '127.0.0.1', '2026-09-10 16:43:34');
INSERT INTO `audit_log` VALUES (12, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-10 16:54:03');
INSERT INTO `audit_log` VALUES (13, 2, 'weo', '登出', '认证', '用户 weo 登出', '127.0.0.1', '2026-09-10 17:01:45');
INSERT INTO `audit_log` VALUES (14, 2, 'weo', '登录', '认证', '用户 weo 登录成功', '127.0.0.1', '2026-09-10 17:02:01');
INSERT INTO `audit_log` VALUES (15, 2, 'weo', '登出', '认证', '用户 weo 登出', '127.0.0.1', '2026-09-10 17:23:38');
INSERT INTO `audit_log` VALUES (16, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-11 07:17:17');
INSERT INTO `audit_log` VALUES (17, 1, 'admin', '登出', '认证', '用户 admin 登出', '127.0.0.1', '2026-09-11 07:17:45');
INSERT INTO `audit_log` VALUES (18, 2, 'weo', '登录', '认证', '用户 weo 登录成功', '127.0.0.1', '2026-09-11 07:18:09');
INSERT INTO `audit_log` VALUES (19, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 12:13:57');
INSERT INTO `audit_log` VALUES (20, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 12:13:57');
INSERT INTO `audit_log` VALUES (21, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 12:14:18');
INSERT INTO `audit_log` VALUES (22, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 12:14:18');
INSERT INTO `audit_log` VALUES (23, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 12:14:20');
INSERT INTO `audit_log` VALUES (24, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 12:14:21');
INSERT INTO `audit_log` VALUES (25, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 12:14:43');
INSERT INTO `audit_log` VALUES (26, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 12:14:43');
INSERT INTO `audit_log` VALUES (27, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B1 × 30', 'testclient', '2026-09-11 12:14:43');
INSERT INTO `audit_log` VALUES (28, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B2 × 50', 'testclient', '2026-09-11 12:14:43');
INSERT INTO `audit_log` VALUES (29, 3, 'smoke_wh', '出库', '批次库存', '科室领用出库 联调测试阿莫西林 × 40（单据号 MANUAL20260911121443）', 'testclient', '2026-09-11 12:14:43');
INSERT INTO `audit_log` VALUES (30, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', 'testclient', '2026-09-11 12:14:44');
INSERT INTO `audit_log` VALUES (31, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', 'testclient', '2026-09-11 12:14:44');
INSERT INTO `audit_log` VALUES (32, 2, 'weo', '登出', '认证', '用户 weo 登出', '127.0.0.1', '2026-09-11 12:17:27');
INSERT INTO `audit_log` VALUES (33, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', '127.0.0.1', '2026-09-11 12:17:53');
INSERT INTO `audit_log` VALUES (34, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (35, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (36, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B1 × 30', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (37, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B2 × 50', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (38, 3, 'smoke_wh', '出库', '批次库存', '科室领用出库 联调测试阿莫西林 × 40（单据号 MANUAL20260911122044）', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (39, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (40, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', 'testclient', '2026-09-11 12:20:45');
INSERT INTO `audit_log` VALUES (41, 3, 'smoke_wh', '登出', '认证', '用户 smoke_wh 登出', '127.0.0.1', '2026-09-11 14:04:43');
INSERT INTO `audit_log` VALUES (42, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', '127.0.0.1', '2026-09-11 14:05:39');
INSERT INTO `audit_log` VALUES (43, 4, 'smoke_pha', '登出', '认证', '用户 smoke_pha 登出', '127.0.0.1', '2026-09-11 14:08:30');
INSERT INTO `audit_log` VALUES (44, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', '127.0.0.1', '2026-09-11 14:47:56');
INSERT INTO `audit_log` VALUES (45, 4, 'smoke_pha', '登出', '认证', '用户 smoke_pha 登出', '127.0.0.1', '2026-09-11 16:39:53');
INSERT INTO `audit_log` VALUES (46, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', '127.0.0.1', '2026-09-11 16:40:06');
INSERT INTO `audit_log` VALUES (47, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 17:45:39');
INSERT INTO `audit_log` VALUES (48, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 17:45:39');
INSERT INTO `audit_log` VALUES (49, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B1 × 30', 'testclient', '2026-09-11 17:45:39');
INSERT INTO `audit_log` VALUES (50, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B2 × 50', 'testclient', '2026-09-11 17:45:39');
INSERT INTO `audit_log` VALUES (51, 3, 'smoke_wh', '出库', '批次库存', '科室领用出库 联调测试阿莫西林 × 40（单据号 MANUAL20260911174539）', 'testclient', '2026-09-11 17:45:40');
INSERT INTO `audit_log` VALUES (52, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', 'testclient', '2026-09-11 17:45:40');
INSERT INTO `audit_log` VALUES (53, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', 'testclient', '2026-09-11 17:45:40');
INSERT INTO `audit_log` VALUES (54, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-11 17:46:02');
INSERT INTO `audit_log` VALUES (55, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-11 17:46:02');
INSERT INTO `audit_log` VALUES (56, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B1 × 30', 'testclient', '2026-09-11 17:46:02');
INSERT INTO `audit_log` VALUES (57, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B2 × 50', 'testclient', '2026-09-11 17:46:03');
INSERT INTO `audit_log` VALUES (58, 3, 'smoke_wh', '出库', '批次库存', '科室领用出库 联调测试阿莫西林 × 40（单据号 MANUAL20260911174602）', 'testclient', '2026-09-11 17:46:03');
INSERT INTO `audit_log` VALUES (59, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', 'testclient', '2026-09-11 17:46:03');
INSERT INTO `audit_log` VALUES (60, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', 'testclient', '2026-09-11 17:46:03');
INSERT INTO `audit_log` VALUES (61, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', '127.0.0.1', '2026-09-13 17:12:10');
INSERT INTO `audit_log` VALUES (62, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', '127.0.0.1', '2026-09-14 07:44:52');
INSERT INTO `audit_log` VALUES (63, 4, 'smoke_pha', '登出', '认证', '用户 smoke_pha 登出', '127.0.0.1', '2026-09-14 13:32:24');
INSERT INTO `audit_log` VALUES (64, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-14 13:32:43');
INSERT INTO `audit_log` VALUES (65, 1, 'admin', '登出', '认证', '用户 admin 登出', '127.0.0.1', '2026-09-14 13:33:12');
INSERT INTO `audit_log` VALUES (66, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', '127.0.0.1', '2026-09-14 13:33:20');
INSERT INTO `audit_log` VALUES (67, 4, 'smoke_pha', '登出', '认证', '用户 smoke_pha 登出', '127.0.0.1', '2026-09-14 13:33:45');
INSERT INTO `audit_log` VALUES (68, 2, 'weo', '登录', '认证', '用户 weo 登录成功', '127.0.0.1', '2026-09-14 13:34:00');
INSERT INTO `audit_log` VALUES (69, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-14 17:44:14');
INSERT INTO `audit_log` VALUES (70, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-14 17:44:15');
INSERT INTO `audit_log` VALUES (71, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B1 × 30', 'testclient', '2026-09-14 17:44:15');
INSERT INTO `audit_log` VALUES (72, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B2 × 50', 'testclient', '2026-09-14 17:44:15');
INSERT INTO `audit_log` VALUES (73, 3, 'smoke_wh', '出库', '批次库存', '科室领用出库 联调测试阿莫西林 × 40（单据号 MANUAL20260914174414）', 'testclient', '2026-09-14 17:44:15');
INSERT INTO `audit_log` VALUES (74, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', 'testclient', '2026-09-14 17:44:15');
INSERT INTO `audit_log` VALUES (75, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', 'testclient', '2026-09-14 17:44:15');
INSERT INTO `audit_log` VALUES (76, 1, 'admin', '登录', '认证', '用户 admin 登录成功', 'testclient', '2026-09-14 17:44:38');
INSERT INTO `audit_log` VALUES (77, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', 'testclient', '2026-09-14 17:44:38');
INSERT INTO `audit_log` VALUES (78, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B1 × 30', 'testclient', '2026-09-14 17:44:38');
INSERT INTO `audit_log` VALUES (79, 3, 'smoke_wh', '入库', '批次库存', '期初入库 联调测试阿莫西林 批号SMK-B2 × 50', 'testclient', '2026-09-14 17:44:38');
INSERT INTO `audit_log` VALUES (80, 3, 'smoke_wh', '出库', '批次库存', '科室领用出库 联调测试阿莫西林 × 40（单据号 MANUAL20260914174438）', 'testclient', '2026-09-14 17:44:38');
INSERT INTO `audit_log` VALUES (81, 4, 'smoke_pha', '登录', '认证', '用户 smoke_pha 登录成功', 'testclient', '2026-09-14 17:44:38');
INSERT INTO `audit_log` VALUES (82, 5, 'smoke_doc', '登录', '认证', '用户 smoke_doc 登录成功', 'testclient', '2026-09-14 17:44:39');
INSERT INTO `audit_log` VALUES (83, 3, 'smoke_wh', '新增', '采购订单', '创建订单 PO000001', 'testclient', '2026-09-14 17:44:39');
INSERT INTO `audit_log` VALUES (84, 3, 'smoke_wh', '状态变更', '采购订单', '订单 PO000001 submit → 待审批', 'testclient', '2026-09-14 17:44:39');
INSERT INTO `audit_log` VALUES (85, 3, 'smoke_wh', '状态变更', '采购订单', '订单 PO000001 approve → 已批准', 'testclient', '2026-09-14 17:44:39');
INSERT INTO `audit_log` VALUES (86, 3, 'smoke_wh', '新增', '验收入库', '创建入库单 IN000001', 'testclient', '2026-09-14 17:44:39');
INSERT INTO `audit_log` VALUES (87, 3, 'smoke_wh', '审核', '验收入库', '入库单 IN000001 审核通过，订单 PO000001 → 已完成', 'testclient', '2026-09-14 17:44:39');
INSERT INTO `audit_log` VALUES (88, 2, 'weo', '登出', '认证', '用户 weo 登出', '127.0.0.1', '2026-09-14 17:47:40');
INSERT INTO `audit_log` VALUES (89, 3, 'smoke_wh', '登录', '认证', '用户 smoke_wh 登录成功', '127.0.0.1', '2026-09-14 17:47:50');
INSERT INTO `audit_log` VALUES (90, 1, 'admin', '登录', '认证', '用户 admin 登录成功', '127.0.0.1', '2026-09-15 08:59:31');
INSERT INTO `audit_log` VALUES (91, 1, 'admin', '登出', '认证', '用户 admin 登出', '127.0.0.1', '2026-09-15 09:00:48');
INSERT INTO `audit_log` VALUES (92, 11, 'wh_admin', '登录', '认证', '用户 wh_admin 登录成功', '127.0.0.1', '2026-09-15 09:01:04');
INSERT INTO `audit_log` VALUES (93, 11, 'wh_admin', '新增', '供应商资质', '为供应商#3添加资质 药品经营许可证', '127.0.0.1', '2026-09-15 09:02:35');

-- ----------------------------
-- Table structure for category
-- ----------------------------
DROP TABLE IF EXISTS `category`;
CREATE TABLE `category`  (
  `category_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `parent_id` int NULL DEFAULT NULL,
  PRIMARY KEY (`category_id`) USING BTREE,
  INDEX `parent_id`(`parent_id` ASC) USING BTREE,
  CONSTRAINT `category_ibfk_1` FOREIGN KEY (`parent_id`) REFERENCES `category` (`category_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 17 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of category
-- ----------------------------
INSERT INTO `category` VALUES (9, '抗微生物药', NULL);
INSERT INTO `category` VALUES (10, '青霉素类', 9);
INSERT INTO `category` VALUES (11, '头孢菌素类', 9);
INSERT INTO `category` VALUES (12, '心血管系统用药', NULL);
INSERT INTO `category` VALUES (13, '降压药', 12);
INSERT INTO `category` VALUES (14, '调脂药', 12);
INSERT INTO `category` VALUES (15, '消化系统用药', NULL);
INSERT INTO `category` VALUES (16, '激素及影响内分泌药', NULL);

-- ----------------------------
-- Table structure for drug_apply
-- ----------------------------
DROP TABLE IF EXISTS `drug_apply`;
CREATE TABLE `drug_apply`  (
  `apply_id` int NOT NULL AUTO_INCREMENT,
  `apply_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `apply_warehouse_id` int NOT NULL,
  `target_warehouse_id` int NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `apply_user_id` int NOT NULL,
  `audit_user_id` int NULL DEFAULT NULL,
  `outbound_at` datetime NULL DEFAULT NULL,
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`apply_id`) USING BTREE,
  UNIQUE INDEX `apply_no`(`apply_no` ASC) USING BTREE,
  INDEX `apply_warehouse_id`(`apply_warehouse_id` ASC) USING BTREE,
  INDEX `target_warehouse_id`(`target_warehouse_id` ASC) USING BTREE,
  CONSTRAINT `drug_apply_ibfk_1` FOREIGN KEY (`apply_warehouse_id`) REFERENCES `warehouse` (`warehouse_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `drug_apply_ibfk_2` FOREIGN KEY (`target_warehouse_id`) REFERENCES `warehouse` (`warehouse_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of drug_apply
-- ----------------------------

-- ----------------------------
-- Table structure for drug_apply_detail
-- ----------------------------
DROP TABLE IF EXISTS `drug_apply_detail`;
CREATE TABLE `drug_apply_detail`  (
  `detail_id` int NOT NULL AUTO_INCREMENT,
  `apply_id` int NOT NULL,
  `drug_id` int NOT NULL,
  `apply_num` int NOT NULL,
  `real_send_num` int NULL DEFAULT NULL,
  PRIMARY KEY (`detail_id`) USING BTREE,
  INDEX `apply_id`(`apply_id` ASC) USING BTREE,
  INDEX `drug_id`(`drug_id` ASC) USING BTREE,
  CONSTRAINT `drug_apply_detail_ibfk_1` FOREIGN KEY (`apply_id`) REFERENCES `drug_apply` (`apply_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `drug_apply_detail_ibfk_2` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of drug_apply_detail
-- ----------------------------

-- ----------------------------
-- Table structure for drug_batch
-- ----------------------------
DROP TABLE IF EXISTS `drug_batch`;
CREATE TABLE `drug_batch`  (
  `batch_id` bigint NOT NULL AUTO_INCREMENT,
  `drug_id` int NOT NULL,
  `warehouse_id` int NOT NULL,
  `batch_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `valid_date` date NOT NULL,
  `stock_num` int NOT NULL,
  `is_expired` tinyint(1) NOT NULL,
  `storage_location` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`batch_id`) USING BTREE,
  UNIQUE INDEX `uq_drug_batch`(`drug_id` ASC, `warehouse_id` ASC, `batch_no` ASC, `valid_date` ASC) USING BTREE,
  INDEX `warehouse_id`(`warehouse_id` ASC) USING BTREE,
  CONSTRAINT `drug_batch_ibfk_1` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `drug_batch_ibfk_2` FOREIGN KEY (`warehouse_id`) REFERENCES `warehouse` (`warehouse_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 21 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of drug_batch
-- ----------------------------
INSERT INTO `drug_batch` VALUES (10, 11, 6, 'AMX2601', '2028-01-28', 200, 0, 'A-01-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (11, 15, 6, 'OME2602', '2027-11-09', 150, 0, 'A-02-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (12, 17, 6, 'INS2603', '2027-07-12', 60, 0, 'C-01-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (13, 17, 7, 'INS2603', '2027-06-22', 15, 0, 'C-01-02', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (14, 13, 7, 'AML2604', '2027-09-10', 80, 0, 'B-01-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (15, 13, 6, 'AML2506', '2027-01-13', 90, 0, 'A-03-02', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (16, 12, 6, 'CFX2508', '2026-10-10', 40, 0, 'A-04-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (17, 11, 6, 'AMX2501', '2026-09-05', 30, 1, 'A-01-02', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (18, 20, 6, 'NS2601', '2028-05-07', 150, 0, 'D-01-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (19, 19, 6, 'MCA2602', '2027-12-09', 5, 0, 'A-05-01', '2026-09-15 07:08:20');
INSERT INTO `drug_batch` VALUES (20, 18, 6, 'IBU2601', '2028-01-08', 0, 0, 'A-06-01', '2026-09-15 07:08:20');

-- ----------------------------
-- Table structure for drug_category
-- ----------------------------
DROP TABLE IF EXISTS `drug_category`;
CREATE TABLE `drug_category`  (
  `drug_id` int NOT NULL,
  `category_id` int NOT NULL,
  PRIMARY KEY (`drug_id`, `category_id`) USING BTREE,
  INDEX `category_id`(`category_id` ASC) USING BTREE,
  CONSTRAINT `drug_category_ibfk_1` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `drug_category_ibfk_2` FOREIGN KEY (`category_id`) REFERENCES `category` (`category_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of drug_category
-- ----------------------------
INSERT INTO `drug_category` VALUES (11, 10);
INSERT INTO `drug_category` VALUES (12, 11);
INSERT INTO `drug_category` VALUES (13, 13);
INSERT INTO `drug_category` VALUES (14, 14);
INSERT INTO `drug_category` VALUES (15, 15);
INSERT INTO `drug_category` VALUES (17, 16);

-- ----------------------------
-- Table structure for drug_info
-- ----------------------------
DROP TABLE IF EXISTS `drug_info`;
CREATE TABLE `drug_info`  (
  `drug_id` int NOT NULL AUTO_INCREMENT,
  `generic_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `trade_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `dosage_form` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `spec` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `conversion_factor` int NOT NULL,
  `min_unit` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `package_unit` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `manufacturer` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `approval_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `national_code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `insurance_code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `insurance_type` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_basic` tinyint(1) NOT NULL,
  `is_central_purchase` tinyint(1) NOT NULL,
  `cp_batch` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `cp_price` float NULL DEFAULT NULL,
  `retail_price` float NOT NULL,
  `high_alert` tinyint(1) NOT NULL,
  `cold_storage` tinyint(1) NOT NULL,
  `threshold` int NOT NULL,
  `expiry_alert_days` int NOT NULL,
  `storage_condition` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `special_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '' COMMENT '特殊管理标志:麻/精一/精二/毒性/放射性',
  `stock_upper` int NULL DEFAULT NULL,
  PRIMARY KEY (`drug_id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 21 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of drug_info
-- ----------------------------
INSERT INTO `drug_info` VALUES (11, '阿莫西林胶囊', '', '胶囊', '0.25g×24粒', 24, '粒', '盒', '演示制药有限公司', '国药准字H202613562', '', 'XD39613562', '甲类', 1, 0, '', NULL, 15.8, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (12, '头孢克肟分散片', '', '片剂', '50mg×12片', 24, '片', '盒', '演示制药有限公司', '国药准字H202657878', '', 'XD27657878', '甲类', 0, 0, '', NULL, 28.5, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (13, '苯磺酸氨氯地平片', '', '片剂', '5mg×28片', 24, '片', '盒', '演示制药有限公司', '国药准字H202624317', '', 'XD10224317', '甲类', 1, 0, '', NULL, 12, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (14, '阿托伐他汀钙片', '', '片剂', '20mg×14片', 24, '片', '盒', '演示制药有限公司', '国药准字H202693189', '', 'XD08193189', '乙类', 0, 1, '第八批', 9.6, 38, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (15, '奥美拉唑肠溶胶囊', '', '胶囊', '20mg×14粒', 24, '粒', '盒', '演示制药有限公司', '国药准字H202684468', '', 'XD62884468', '乙类', 0, 0, '', NULL, 22.4, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (16, '氨茶碱注射液', '', '注射剂', '0.25g×2ml×5支', 5, '支', '盒', '演示制药有限公司', '国药准字H202658960', '', 'XD60358960', '甲类', 0, 0, '', NULL, 16.8, 1, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (17, '生物合成人胰岛素注射液', '', '注射剂', '300IU×3ml×1支', 1, '支', '支', '演示制药有限公司', '国药准字H202649788', '', 'XD55749788', '乙类', 0, 0, '', NULL, 63.5, 1, 1, 10, 180, '冷藏', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (18, '布洛芬缓释胶囊', '', '胶囊', '0.3g×20粒', 24, '粒', '盒', '演示制药有限公司', '国药准字H202640922', '', 'XD84940922', '甲类', 0, 0, '', NULL, 18, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (19, '甲钴胺片', '', '片剂', '0.5mg×20片', 24, '片', '盒', '演示制药有限公司', '国药准字H202613217', '', 'XD21013217', '甲类', 0, 0, '', NULL, 25.6, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', NULL);
INSERT INTO `drug_info` VALUES (20, '氯化钠注射液(集采)', '', '注射剂', '0.9%×250ml×1瓶', 1, '瓶', '瓶', '演示制药有限公司', '国药准字H202607205', '', 'XD56707205', '甲类', 0, 1, '第七批', 1.8, 4.2, 0, 0, 10, 180, '常温', '启用', 0, '2026-09-15 07:08:20', '', 100);

-- ----------------------------
-- Table structure for inbound_detail
-- ----------------------------
DROP TABLE IF EXISTS `inbound_detail`;
CREATE TABLE `inbound_detail`  (
  `detail_id` int NOT NULL AUTO_INCREMENT,
  `inbound_id` int NOT NULL,
  `order_detail_id` int NULL DEFAULT NULL,
  `drug_id` int NOT NULL,
  `batch_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `valid_date` date NOT NULL,
  `inbound_num` int NOT NULL,
  `price` float NOT NULL,
  `trace_codes` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`detail_id`) USING BTREE,
  INDEX `inbound_id`(`inbound_id` ASC) USING BTREE,
  INDEX `drug_id`(`drug_id` ASC) USING BTREE,
  CONSTRAINT `inbound_detail_ibfk_1` FOREIGN KEY (`inbound_id`) REFERENCES `inbound_order` (`inbound_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `inbound_detail_ibfk_2` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of inbound_detail
-- ----------------------------

-- ----------------------------
-- Table structure for inbound_order
-- ----------------------------
DROP TABLE IF EXISTS `inbound_order`;
CREATE TABLE `inbound_order`  (
  `inbound_id` int NOT NULL AUTO_INCREMENT,
  `inbound_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `order_id` int NULL DEFAULT NULL,
  `supplier_id` int NULL DEFAULT NULL,
  `warehouse_id` int NOT NULL,
  `inbound_type` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `creator_id` int NOT NULL,
  `auditor_id` int NULL DEFAULT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`inbound_id`) USING BTREE,
  UNIQUE INDEX `inbound_no`(`inbound_no` ASC) USING BTREE,
  INDEX `order_id`(`order_id` ASC) USING BTREE,
  INDEX `supplier_id`(`supplier_id` ASC) USING BTREE,
  INDEX `warehouse_id`(`warehouse_id` ASC) USING BTREE,
  CONSTRAINT `inbound_order_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `purchase_order` (`order_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `inbound_order_ibfk_2` FOREIGN KEY (`supplier_id`) REFERENCES `supplier_info` (`supplier_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `inbound_order_ibfk_3` FOREIGN KEY (`warehouse_id`) REFERENCES `warehouse` (`warehouse_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of inbound_order
-- ----------------------------

-- ----------------------------
-- Table structure for inventory_snapshot
-- ----------------------------
DROP TABLE IF EXISTS `inventory_snapshot`;
CREATE TABLE `inventory_snapshot`  (
  `snapshot_id` int NOT NULL AUTO_INCREMENT,
  `stocktake_id` int NOT NULL,
  `batch_id` bigint NOT NULL,
  `drug_id` int NOT NULL,
  `batch_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `valid_date` date NOT NULL,
  `book_num` int NOT NULL,
  `actual_num` int NULL DEFAULT NULL,
  PRIMARY KEY (`snapshot_id`) USING BTREE,
  INDEX `stocktake_id`(`stocktake_id` ASC) USING BTREE,
  INDEX `batch_id`(`batch_id` ASC) USING BTREE,
  INDEX `drug_id`(`drug_id` ASC) USING BTREE,
  CONSTRAINT `inventory_snapshot_ibfk_1` FOREIGN KEY (`stocktake_id`) REFERENCES `stocktake` (`stocktake_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `inventory_snapshot_ibfk_2` FOREIGN KEY (`batch_id`) REFERENCES `drug_batch` (`batch_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `inventory_snapshot_ibfk_3` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of inventory_snapshot
-- ----------------------------

-- ----------------------------
-- Table structure for inventory_transaction
-- ----------------------------
DROP TABLE IF EXISTS `inventory_transaction`;
CREATE TABLE `inventory_transaction`  (
  `trans_id` bigint NOT NULL AUTO_INCREMENT,
  `batch_id` bigint NOT NULL,
  `trans_type` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `biz_type` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `change_num` int NOT NULL,
  `before_num` int NOT NULL,
  `after_num` int NOT NULL,
  `biz_doc_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `operator_id` int NOT NULL,
  `operator_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`trans_id`) USING BTREE,
  INDEX `batch_id`(`batch_id` ASC) USING BTREE,
  CONSTRAINT `inventory_transaction_ibfk_1` FOREIGN KEY (`batch_id`) REFERENCES `drug_batch` (`batch_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 39 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of inventory_transaction
-- ----------------------------
INSERT INTO `inventory_transaction` VALUES (26, 10, '入库', '期初入库', 200, 0, 200, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (27, 11, '入库', '期初入库', 150, 0, 150, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (28, 12, '入库', '期初入库', 60, 0, 60, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (29, 13, '入库', '期初入库', 20, 0, 20, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (30, 14, '入库', '期初入库', 80, 0, 80, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (31, 15, '入库', '期初入库', 90, 0, 90, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (32, 16, '入库', '期初入库', 40, 0, 40, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (33, 17, '入库', '期初入库', 30, 0, 30, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (34, 18, '入库', '期初入库', 150, 0, 150, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (35, 19, '入库', '期初入库', 5, 0, 5, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (36, 20, '入库', '期初入库', 50, 0, 50, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (37, 20, '出库', '科室领用出库', -50, 50, 0, '', 0, '系统', '2026-09-15 07:08:20');
INSERT INTO `inventory_transaction` VALUES (38, 13, '出库', '科室领用出库', -5, 20, 15, '', 0, '系统', '2026-09-15 07:08:20');

-- ----------------------------
-- Table structure for outbound_detail
-- ----------------------------
DROP TABLE IF EXISTS `outbound_detail`;
CREATE TABLE `outbound_detail`  (
  `detail_id` int NOT NULL AUTO_INCREMENT,
  `outbound_id` int NOT NULL,
  `batch_id` bigint NOT NULL,
  `drug_id` int NOT NULL,
  `outbound_num` int NOT NULL,
  PRIMARY KEY (`detail_id`) USING BTREE,
  INDEX `outbound_id`(`outbound_id` ASC) USING BTREE,
  INDEX `batch_id`(`batch_id` ASC) USING BTREE,
  INDEX `drug_id`(`drug_id` ASC) USING BTREE,
  CONSTRAINT `outbound_detail_ibfk_1` FOREIGN KEY (`outbound_id`) REFERENCES `outbound_order` (`outbound_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `outbound_detail_ibfk_2` FOREIGN KEY (`batch_id`) REFERENCES `drug_batch` (`batch_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `outbound_detail_ibfk_3` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of outbound_detail
-- ----------------------------

-- ----------------------------
-- Table structure for outbound_order
-- ----------------------------
DROP TABLE IF EXISTS `outbound_order`;
CREATE TABLE `outbound_order`  (
  `outbound_id` int NOT NULL AUTO_INCREMENT,
  `outbound_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` int NOT NULL,
  `outbound_type` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `reason` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `supplier_id` int NULL DEFAULT NULL,
  `creator_id` int NOT NULL,
  `reviewer_id` int NULL DEFAULT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `apply_id` int NULL DEFAULT NULL,
  PRIMARY KEY (`outbound_id`) USING BTREE,
  UNIQUE INDEX `outbound_no`(`outbound_no` ASC) USING BTREE,
  INDEX `warehouse_id`(`warehouse_id` ASC) USING BTREE,
  INDEX `supplier_id`(`supplier_id` ASC) USING BTREE,
  CONSTRAINT `outbound_order_ibfk_1` FOREIGN KEY (`warehouse_id`) REFERENCES `warehouse` (`warehouse_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `outbound_order_ibfk_2` FOREIGN KEY (`supplier_id`) REFERENCES `supplier_info` (`supplier_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of outbound_order
-- ----------------------------

-- ----------------------------
-- Table structure for purchase_order
-- ----------------------------
DROP TABLE IF EXISTS `purchase_order`;
CREATE TABLE `purchase_order`  (
  `order_id` int NOT NULL AUTO_INCREMENT,
  `order_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `supplier_id` int NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `total_amount` float NOT NULL,
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `creator_id` int NOT NULL,
  `auditor_id` int NULL DEFAULT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`order_id`) USING BTREE,
  UNIQUE INDEX `order_no`(`order_no` ASC) USING BTREE,
  INDEX `supplier_id`(`supplier_id` ASC) USING BTREE,
  CONSTRAINT `purchase_order_ibfk_1` FOREIGN KEY (`supplier_id`) REFERENCES `supplier_info` (`supplier_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of purchase_order
-- ----------------------------

-- ----------------------------
-- Table structure for purchase_order_detail
-- ----------------------------
DROP TABLE IF EXISTS `purchase_order_detail`;
CREATE TABLE `purchase_order_detail`  (
  `detail_id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `drug_id` int NOT NULL,
  `price` float NOT NULL,
  `order_num` int NOT NULL,
  `arrived_num` int NOT NULL,
  PRIMARY KEY (`detail_id`) USING BTREE,
  INDEX `order_id`(`order_id` ASC) USING BTREE,
  INDEX `drug_id`(`drug_id` ASC) USING BTREE,
  CONSTRAINT `purchase_order_detail_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `purchase_order` (`order_id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `purchase_order_detail_ibfk_2` FOREIGN KEY (`drug_id`) REFERENCES `drug_info` (`drug_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of purchase_order_detail
-- ----------------------------

-- ----------------------------
-- Table structure for stocktake
-- ----------------------------
DROP TABLE IF EXISTS `stocktake`;
CREATE TABLE `stocktake`  (
  `stocktake_id` int NOT NULL AUTO_INCREMENT,
  `stocktake_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` int NOT NULL,
  `take_type` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_locked` tinyint(1) NOT NULL,
  `diff_amount` float NOT NULL,
  `reason` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `creator_id` int NOT NULL,
  `auditor_id` int NULL DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `finished_at` datetime NULL DEFAULT NULL,
  PRIMARY KEY (`stocktake_id`) USING BTREE,
  UNIQUE INDEX `stocktake_no`(`stocktake_no` ASC) USING BTREE,
  INDEX `warehouse_id`(`warehouse_id` ASC) USING BTREE,
  CONSTRAINT `stocktake_ibfk_1` FOREIGN KEY (`warehouse_id`) REFERENCES `warehouse` (`warehouse_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of stocktake
-- ----------------------------

-- ----------------------------
-- Table structure for supplier_info
-- ----------------------------
DROP TABLE IF EXISTS `supplier_info`;
CREATE TABLE `supplier_info`  (
  `supplier_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `credit_code` varchar(18) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `legal_person` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `contact_person` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `contact_phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `address` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `business_scope` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `bank_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `bank_account` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `capacity_eval` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `reputation` int NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`supplier_id`) USING BTREE,
  UNIQUE INDEX `name`(`name` ASC) USING BTREE,
  UNIQUE INDEX `credit_code`(`credit_code` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of supplier_info
-- ----------------------------
INSERT INTO `supplier_info` VALUES (2, '国药控股医药有限公司', '91110000MA01DEMO01', '张演示', '李业务', '010-66668888', '', '北京市演示区1号', '中成药、化学药制剂、抗生素', '', '', '', 92, '启用', 0, '2026-09-15 07:08:20');
INSERT INTO `supplier_info` VALUES (3, '华润医药商业集团有限公司', '91110000MA01DEMO02', '张演示', '李业务', '010-66668888', '', '北京市演示区1号', '中成药、化学药制剂、抗生素', '', '', '', 92, '启用', 0, '2026-09-15 07:08:20');
INSERT INTO `supplier_info` VALUES (4, '上海医药分销控股有限公司', '91110000MA01DEMO03', '张演示', '李业务', '010-66668888', '', '北京市演示区1号', '中成药、化学药制剂、抗生素', '', '', '', 92, '启用', 0, '2026-09-15 07:08:20');

-- ----------------------------
-- Table structure for supplier_qualification
-- ----------------------------
DROP TABLE IF EXISTS `supplier_qualification`;
CREATE TABLE `supplier_qualification`  (
  `qual_id` int NOT NULL AUTO_INCREMENT,
  `supplier_id` int NOT NULL,
  `qual_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `qual_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `issue_org` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `valid_from` date NOT NULL,
  `valid_until` date NOT NULL,
  `attachment` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`qual_id`) USING BTREE,
  INDEX `supplier_id`(`supplier_id` ASC) USING BTREE,
  CONSTRAINT `supplier_qualification_ibfk_1` FOREIGN KEY (`supplier_id`) REFERENCES `supplier_info` (`supplier_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of supplier_qualification
-- ----------------------------
INSERT INTO `supplier_qualification` VALUES (1, 2, '营业执照', 'QUAL020', '演示市监局', '2024-10-15', '2029-03-03', '', '2026-09-15 07:08:20');
INSERT INTO `supplier_qualification` VALUES (2, 2, '药品经营许可证', 'QUAL021', '演示市监局', '2025-08-11', '2027-04-03', '', '2026-09-15 07:08:20');
INSERT INTO `supplier_qualification` VALUES (3, 3, '营业执照', 'QUAL030', '演示市监局', '2024-10-15', '2029-03-03', '', '2026-09-15 07:08:20');
INSERT INTO `supplier_qualification` VALUES (4, 3, '药品经营许可证', 'QUAL031', '演示市监局', '2023-12-20', '2026-10-10', '', '2026-09-15 07:08:20');
INSERT INTO `supplier_qualification` VALUES (5, 4, '营业执照', 'QUAL040', '演示市监局', '2024-10-15', '2029-03-03', '', '2026-09-15 07:08:20');
INSERT INTO `supplier_qualification` VALUES (6, 4, '药品经营许可证', 'QUAL041', '演示市监局', '2023-09-11', '2026-08-16', '', '2026-09-15 07:08:20');
INSERT INTO `supplier_qualification` VALUES (7, 3, '药品经营许可证', '43yewrewrywer', 'ewryewryeruyrteuretu', '2026-09-15', '2027-10-13', '', '2026-09-15 09:02:35');

-- ----------------------------
-- Table structure for trace_code_record
-- ----------------------------
DROP TABLE IF EXISTS `trace_code_record`;
CREATE TABLE `trace_code_record`  (
  `trace_id` int NOT NULL AUTO_INCREMENT,
  `batch_id` bigint NOT NULL,
  `trace_code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `inbound_no` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`trace_id`) USING BTREE,
  UNIQUE INDEX `trace_code`(`trace_code` ASC) USING BTREE,
  INDEX `batch_id`(`batch_id` ASC) USING BTREE,
  CONSTRAINT `trace_code_record_ibfk_1` FOREIGN KEY (`batch_id`) REFERENCES `drug_batch` (`batch_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of trace_code_record
-- ----------------------------

-- ----------------------------
-- Table structure for user
-- ----------------------------
DROP TABLE IF EXISTS `user`;
CREATE TABLE `user`  (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `real_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `role` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_deleted` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`user_id`) USING BTREE,
  UNIQUE INDEX `username`(`username` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 16 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of user
-- ----------------------------
INSERT INTO `user` VALUES (1, 'admin', 'b1b313c4e872c295fb124ac27e970662$7edbd6846f9212ecbacf7961dc842ee5cd238b1642714eaf34091f1fb6ecb072', '系统管理员', 'admin', '启用', 0, '2026-09-09 19:09:08');
INSERT INTO `user` VALUES (11, 'wh_admin', 'b1b313c4e872c295fb124ac27e970662$7edbd6846f9212ecbacf7961dc842ee5cd238b1642714eaf34091f1fb6ecb072', '药库管理员', 'warehouse_admin', '启用', 0, '2026-09-15 07:08:20');
INSERT INTO `user` VALUES (12, 'pha_out', 'b1b313c4e872c295fb124ac27e970662$7edbd6846f9212ecbacf7961dc842ee5cd238b1642714eaf34091f1fb6ecb072', '门诊药师-王敏', 'outpatient_pharmacist', '启用', 0, '2026-09-15 07:08:20');
INSERT INTO `user` VALUES (13, 'pha_in', 'b1b313c4e872c295fb124ac27e970662$7edbd6846f9212ecbacf7961dc842ee5cd238b1642714eaf34091f1fb6ecb072', '住院药师-李强', 'inpatient_pharmacist', '启用', 0, '2026-09-15 07:08:20');
INSERT INTO `user` VALUES (14, 'director', 'b1b313c4e872c295fb124ac27e970662$7edbd6846f9212ecbacf7961dc842ee5cd238b1642714eaf34091f1fb6ecb072', '药学部主任-赵芸', 'director', '启用', 0, '2026-09-15 07:08:20');
INSERT INTO `user` VALUES (15, 'doctor', 'b1b313c4e872c295fb124ac27e970662$7edbd6846f9212ecbacf7961dc842ee5cd238b1642714eaf34091f1fb6ecb072', '临床医生-陈晨', 'doctor', '启用', 0, '2026-09-15 07:08:20');

-- ----------------------------
-- Table structure for warehouse
-- ----------------------------
DROP TABLE IF EXISTS `warehouse`;
CREATE TABLE `warehouse`  (
  `warehouse_id` int NOT NULL AUTO_INCREMENT,
  `warehouse_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_type` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `address` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`warehouse_id`) USING BTREE,
  UNIQUE INDEX `warehouse_name`(`warehouse_name` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 10 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of warehouse
-- ----------------------------
INSERT INTO `warehouse` VALUES (6, '主药库', '药库', '1号楼B1层', '启用', '2026-09-15 07:08:20');
INSERT INTO `warehouse` VALUES (7, '门诊药房', '门诊药房', '1号楼2层', '启用', '2026-09-15 07:08:20');
INSERT INTO `warehouse` VALUES (8, '住院药房', '住院药房', '1号楼3层', '启用', '2026-09-15 07:08:20');
INSERT INTO `warehouse` VALUES (9, '急诊药房', '急诊药房', '1号楼1层', '启用', '2026-09-15 07:08:20');

SET FOREIGN_KEY_CHECKS = 1;
