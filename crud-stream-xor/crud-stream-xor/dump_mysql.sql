-- ---------------------------------------------------------
-- Dump MySQL: kripto_crud
-- Tugas Sesi 6 - Implementasi Kriptografi (Stream XOR)
-- Kolom nik, no_hp, alamat berisi data TERENKRIPSI (Base64).
-- Kunci untuk data contoh: kunci-rahasia-123
-- Cara import: mysql -u root -p < dump_mysql.sql
-- ---------------------------------------------------------

CREATE DATABASE IF NOT EXISTS `kripto_crud`
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `kripto_crud`;

DROP TABLE IF EXISTS `pegawai`;
CREATE TABLE `pegawai` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nama` VARCHAR(100) NOT NULL,
  `nik` VARCHAR(255) NOT NULL COMMENT 'terenkripsi Stream XOR (Base64)',
  `no_hp` VARCHAR(255) NOT NULL COMMENT 'terenkripsi Stream XOR (Base64)',
  `alamat` TEXT NOT NULL COMMENT 'terenkripsi Stream XOR (Base64)',
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `pegawai` (`id`,`nama`,`nik`,`no_hp`,`alamat`) VALUES
(1,'Budi Santoso','IZdedIslLGdF58qHePu3xeVzDjX/F7Yd','b7q/JI+Nl6LEkzte3JCPQUl+RQ4=','MTAhR7mO/2Fe8o+lw6FSVaMbFFUx6FDDcTqdZxQwo0hZIOc='),
(2,'Siti Aminah','joFKj3gYSocyy6DT+Q+YLxQjNGaTE2OM','JuxHhxITka3DqGY86YPsbcem0tk=','EJ7WoNBS9d6FffBy5gcS2Ffng35PbmyGy3c7/O0etaphIdQtnG8='),
(3,'Andi Pratama','YCc/jsaJQiqS3o/nmmd3OUYCFytXfAcV','rhCiWvkn52PAaveG2K5GOkPtiW0=','qfzuovl07b+Rc8aj+gwrdMfeS2fe3Oi/WO43JXC5EHZkULM=');
