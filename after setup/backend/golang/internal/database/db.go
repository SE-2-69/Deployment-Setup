package database

import (
	"fmt"
	"log"
	"os"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"example.com/backend/internal/models"
)

// getenv คืนค่า env หรือค่าเริ่มต้นถ้าไม่ได้ตั้ง
func getenv(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}

func Connect() *gorm.DB {
	// [DEPLOY] STEP B2: ค่าเชื่อมต่อฐานข้อมูลอ่านจาก env ห้ามเขียน host/password ตายตัว
	// ใน Docker DB_HOST คือชื่อ service ของฐานข้อมูล (เช่น postgres) ไม่ใช่ localhost
	// ถ้าตั้ง DATABASE_URL ไว้จะใช้ค่านั้นก่อน (เช่น URL ของ Supabase)
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = fmt.Sprintf("host=%s user=%s password=%s dbname=%s port=%s sslmode=%s TimeZone=Asia/Bangkok",
			getenv("DB_HOST", "localhost"),
			getenv("DB_USER", "postgres"),
			getenv("DB_PASSWORD", "postgres"),
			getenv("DB_NAME", "app_db"),
			getenv("DB_PORT", "5432"),
			getenv("DB_SSLMODE", "disable"),
		)
	}

	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
		log.Fatalf("connect database: %v", err)
	}

	// [DEPLOY] STEP B5: สร้าง/อัปเดตตารางอัตโนมัติตอนเริ่ม (ใส่ทุก model ของโปรเจกต์)
	if err := db.AutoMigrate(&models.Item{}); err != nil {
		log.Fatalf("auto migrate: %v", err)
	}
	return db
}
