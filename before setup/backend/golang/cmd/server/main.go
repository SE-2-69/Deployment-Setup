package main

import (
	"log"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"

	"example.com/backend/internal/database"
	"example.com/backend/internal/handlers"
)

func main() {
	db := database.Connect()

	r := gin.Default()

	corsCfg := cors.DefaultConfig()
	corsCfg.AllowOrigins = []string{"http://localhost:5173"}
	r.Use(cors.New(corsCfg))

	h := handlers.New(db)
	r.GET("/health", h.Health)
	r.GET("/health/db", h.HealthDB)
	r.GET("/items", h.ListItems)
	r.POST("/items", h.CreateItem)

	if err := r.Run("localhost:8080"); err != nil {
		log.Fatal(err)
	}
}
