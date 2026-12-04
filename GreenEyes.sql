-- MySQL dump 10.13  Distrib 26.7.0, for macos15 (x86_64)
--
-- Host: localhost    Database: GreenEyes
-- ------------------------------------------------------
-- Server version	26.7.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
SET @MYSQLDUMP_TEMP_LOG_BIN = @@SESSION.SQL_LOG_BIN;
SET @@SESSION.SQL_LOG_BIN= 0;

--
-- GTID state at the beginning of the backup 
--

--
-- Current Database: `GreenEyes`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `GreenEyes` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `GreenEyes`;

--
-- Table structure for table `Citizen`
--

DROP TABLE IF EXISTS `Citizen`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Citizen` (
  `user_id` int NOT NULL,
  PRIMARY KEY (`user_id`),
  CONSTRAINT `citizen_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `User` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Citizen`
--

LOCK TABLES `Citizen` WRITE;
/*!40000 ALTER TABLE `Citizen` DISABLE KEYS */;
INSERT INTO `Citizen` VALUES (2);
/*!40000 ALTER TABLE `Citizen` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Incident_Report`
--

DROP TABLE IF EXISTS `Incident_Report`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Incident_Report` (
  `report_id` int NOT NULL AUTO_INCREMENT,
  `visual_evidence` varchar(255) DEFAULT NULL,
  `description` text,
  `guest_phone` varchar(15) DEFAULT NULL,
  `guest_name` varchar(100) DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `report_status` varchar(50) NOT NULL,
  `tree_id` int NOT NULL,
  `staff_id` int DEFAULT NULL,
  `citizen_id` int DEFAULT NULL,
  PRIMARY KEY (`report_id`),
  KEY `tree_id` (`tree_id`),
  KEY `staff_id` (`staff_id`),
  KEY `citizen_id` (`citizen_id`),
  CONSTRAINT `incident_report_ibfk_1` FOREIGN KEY (`tree_id`) REFERENCES `Tree` (`tree_id`) ON DELETE CASCADE,
  CONSTRAINT `incident_report_ibfk_2` FOREIGN KEY (`staff_id`) REFERENCES `Staff` (`user_id`) ON DELETE SET NULL,
  CONSTRAINT `incident_report_ibfk_3` FOREIGN KEY (`citizen_id`) REFERENCES `Citizen` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Incident_Report`
--

LOCK TABLES `Incident_Report` WRITE;
/*!40000 ALTER TABLE `Incident_Report` DISABLE KEYS */;
INSERT INTO `Incident_Report` VALUES (1,'/static/uploads/20261121102107_2414071_-_Tran_Gia_Vy.png','Sâu bệnh - Cây nhiều sâu',NULL,NULL,'2026-11-21 10:21:08','3',1,NULL,2),(2,'/static/uploads/20261121102226_2414071_-_Tran_Gia_Vy.png','Sâu bệnh - Cây nhiều sâu',NULL,NULL,'2026-11-21 10:22:26','2',1,NULL,2),(3,'/static/uploads/20261203020057_Anh_man_hinh_2026-12-02_luc_04.37.40.png','Sâu bệnh - Sâu bệnh - Cây lá vàng úa, nhiều sâu',NULL,NULL,'2026-12-03 02:00:57','0',1,NULL,2);
/*!40000 ALTER TABLE `Incident_Report` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_before_incident_insert` BEFORE INSERT ON `incident_report` FOR EACH ROW BEGIN
    IF NEW.citizen_id IS NULL AND (NEW.guest_phone IS NULL OR NEW.guest_name IS NULL) THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Loi: Neu citizen_id la NULL thi guest_phone va guest_name khong duoc de trong';
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_after_incident_insert` AFTER INSERT ON `incident_report` FOR EACH ROW BEGIN
    INSERT INTO Report_Status_History (change_time, reason, report_id, old_status, new_status, user_id)
    VALUES (NEW.created_at, 'Hệ thống tự động ghi nhận khi tạo báo cáo mới', NEW.report_id, NULL, NEW.report_status, NEW.citizen_id);
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `Notification`
--

DROP TABLE IF EXISTS `Notification`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Notification` (
  `notification_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `report_id` int DEFAULT NULL,
  `title` varchar(255) NOT NULL,
  `message` text NOT NULL,
  `is_read` tinyint(1) DEFAULT '0',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`notification_id`),
  KEY `user_id` (`user_id`),
  KEY `report_id` (`report_id`),
  CONSTRAINT `notification_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `User` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `notification_ibfk_2` FOREIGN KEY (`report_id`) REFERENCES `Incident_Report` (`report_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Notification`
--

LOCK TABLES `Notification` WRITE;
/*!40000 ALTER TABLE `Notification` DISABLE KEYS */;
INSERT INTO `Notification` VALUES (1,2,1,'Gửi báo cáo thành công','Báo cáo #1 cho cây #1 đã được gửi và đang chờ cán bộ tiếp nhận.',1,'2026-11-21 10:21:08'),(2,1,1,'Có báo cáo sự cố mới','Báo cáo #1 vừa được gửi cho cây #1. Vui lòng kiểm tra và tiếp nhận.',1,'2026-11-21 10:21:08'),(3,2,1,'Báo cáo đã bị từ chối','Báo cáo #1 (cây #1) đã bị cán bộ từ chối.',1,'2026-11-21 10:21:40'),(4,2,2,'Gửi báo cáo thành công','Báo cáo #2 cho cây #1 đã được gửi và đang chờ cán bộ tiếp nhận.',1,'2026-11-21 10:22:26'),(5,1,2,'Có báo cáo sự cố mới','Báo cáo #2 vừa được gửi cho cây #1. Vui lòng kiểm tra và tiếp nhận.',1,'2026-11-21 10:22:26'),(6,2,2,'Báo cáo đã được tiếp nhận','Báo cáo #2 (cây #1) đã được cán bộ tiếp nhận và đang chờ xử lí.',1,'2026-11-21 10:22:39'),(7,1,2,'Đã tiếp nhận báo cáo','Bạn đã tiếp nhận báo cáo #2 cho cây #1.',1,'2026-11-21 10:22:39'),(8,2,2,'Báo cáo đã được xử lí','Báo cáo #2 (cây #1) đã được cán bộ hoàn tất xử lí.',1,'2026-11-21 10:23:32'),(9,1,2,'Hoàn tất xử lí báo cáo','Báo cáo #2 (cây #1) đã chuyển sang trạng thái Đã xử lí.',1,'2026-11-21 10:23:32'),(10,2,3,'Gửi báo cáo thành công','Báo cáo #3 cho cây #1 đã được gửi và đang chờ cán bộ tiếp nhận.',0,'2026-12-03 02:00:57'),(11,1,3,'Có báo cáo sự cố mới','Báo cáo #3 vừa được gửi cho cây #1. Vui lòng kiểm tra và tiếp nhận.',0,'2026-12-03 02:00:57');
/*!40000 ALTER TABLE `Notification` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Report_Status_History`
--

DROP TABLE IF EXISTS `Report_Status_History`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Report_Status_History` (
  `history_id` int NOT NULL AUTO_INCREMENT,
  `change_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `reason` text,
  `report_id` int NOT NULL,
  `old_status` varchar(50) DEFAULT NULL,
  `new_status` varchar(50) NOT NULL,
  `user_id` int DEFAULT NULL,
  PRIMARY KEY (`history_id`),
  KEY `report_id` (`report_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `report_status_history_ibfk_1` FOREIGN KEY (`report_id`) REFERENCES `Incident_Report` (`report_id`) ON DELETE CASCADE,
  CONSTRAINT `report_status_history_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `User` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Report_Status_History`
--

LOCK TABLES `Report_Status_History` WRITE;
/*!40000 ALTER TABLE `Report_Status_History` DISABLE KEYS */;
INSERT INTO `Report_Status_History` VALUES (1,'2026-11-21 10:21:08','Hệ thống tự động ghi nhận khi tạo báo cáo mới',1,NULL,'0',2),(2,'2026-11-21 10:21:40','Staff từ chối báo cáo',1,'0','3',1),(3,'2026-11-21 10:22:26','Hệ thống tự động ghi nhận khi tạo báo cáo mới',2,NULL,'0',2),(4,'2026-11-21 10:22:39','Staff tiếp nhận báo cáo',2,'0','1',1),(5,'2026-11-21 10:23:32','Hoàn tất xử lí: xong | Ảnh: /static/uploads/resolved_20261121102331_2414071_TranGiaVy.png',2,'1','2',1),(6,'2026-12-03 02:00:57','Hệ thống tự động ghi nhận khi tạo báo cáo mới',3,NULL,'0',2);
/*!40000 ALTER TABLE `Report_Status_History` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Staff`
--

DROP TABLE IF EXISTS `Staff`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Staff` (
  `user_id` int NOT NULL,
  PRIMARY KEY (`user_id`),
  CONSTRAINT `staff_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `User` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Staff`
--

LOCK TABLES `Staff` WRITE;
/*!40000 ALTER TABLE `Staff` DISABLE KEYS */;
INSERT INTO `Staff` VALUES (1);
/*!40000 ALTER TABLE `Staff` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Tree`
--

DROP TABLE IF EXISTS `Tree`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Tree` (
  `tree_id` int NOT NULL AUTO_INCREMENT,
  `latitude` decimal(10,8) NOT NULL,
  `longitude` decimal(11,8) NOT NULL,
  `tree_species_id` varchar(100) DEFAULT NULL,
  `tree_status` varchar(50) NOT NULL,
  PRIMARY KEY (`tree_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Tree`
--

LOCK TABLES `Tree` WRITE;
/*!40000 ALTER TABLE `Tree` DISABLE KEYS */;
INSERT INTO `Tree` VALUES (1,10.88055600,106.80527800,'1','0'),(2,10.88112300,106.80412300,'2','0'),(3,10.88223400,106.80323400,'3','0'),(4,10.87055600,107.80527800,'4','0'),(5,10.88313400,106.80223400,'5','0');
/*!40000 ALTER TABLE `Tree` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `User`
--

DROP TABLE IF EXISTS `User`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `User` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `fullname` varchar(100) NOT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('Staff','Citizen') NOT NULL,
  `gender` varchar(20) DEFAULT NULL,
  `birth_date` date DEFAULT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `User`
--

LOCK TABLES `User` WRITE;
/*!40000 ALTER TABLE `User` DISABLE KEYS */;
INSERT INTO `User` VALUES (1,'Trần Tuyết Hương','0764898905','tuyethuong@gmail.com','scrypt:32768:8:1$osT1RtTJ2SFpOFlm$5cce18e59038a5c9029a492eba1480487e019430c36199d0932b9d687fff22018d46ca8b31591826de8008f29a6ef6dadf0a9e2ecbe61fcbf76f62ac1b7a7259','Staff','Nữ','2026-11-25'),(2,'Gia Vỹ Trần','0909518975','trangiavy222@gmail.com','scrypt:32768:8:1$YpCNzi2C8oe7s66S$d377d79f94dd8bacd593f296752e246969812c6c72751e91356256662c9a86999e988a9cb6a3d09a3c94cab7d9dfec81ad394ebe486b88e7d2015a8d8a7fed66','Citizen','Nam','2026-02-23');
/*!40000 ALTER TABLE `User` ENABLE KEYS */;
UNLOCK TABLES;
SET @@SESSION.SQL_LOG_BIN = @MYSQLDUMP_TEMP_LOG_BIN;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-04 17:50:59
