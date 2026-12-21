package main

import (
	"log"
	"os"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"

	"example.com/backend/internal/database"
	"example.com/backend/internal/handlers"
)

func main() {
	db := database.Connect()

	r := gin.Default()

	// [DEPLOY] STEP B3: CORS อ่านจาก env CORS_ORIGIN (ไม่ตั้ง = อนุญาตทุก origin ตอน dev)
	corsCfg := cors.DefaultConfig()
	if origin := os.Getenv("CORS_ORIGIN"); origin != "" {
		corsCfg.AllowOrigins = []string{origin}
	} else {
		corsCfg.AllowAllOrigins = true
	}
	r.Use(cors.New(corsCfg))

	// [DEPLOY] STEP B4: ทุก route อยู่ใต้ /api
	api := r.Group("/api")
	h := handlers.New(db)
	api.GET("/health", h.Health)
	api.GET("/health/db", h.HealthDB)
	api.GET("/items", h.ListItems)
	api.POST("/items", h.CreateItem)

	// [DEPLOY] STEP B1: ฟังทุก network (":" + port) และอ่าน port จาก env
	// ห้ามใช้ r.Run("localhost:8080") เพราะเรียกจากนอก container ไม่ได้
	port := os.Getenv("SERVER_PORT")
	if port == "" {
		port = "8080"
	}
	log.Printf("API listening on :%s", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatal(err)
	}
}
