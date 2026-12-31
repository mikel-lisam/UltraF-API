package main

import (
	"context"
	"log"
	"os"
	"os/signal"
	"syscall"

	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/config"
	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/health"
	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/queue"
	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/worker"
)

func main() {
	cfg := config.FromEnv()
	client := queue.NewClient(cfg.QueueURL)
	consumer := queue.NewConsumer(client)
	workerService := worker.New(cfg, consumer)

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		health.Serve(ctx, cfg.HealthAddress)
	}()

	log.Printf("starting UltraF worker with %d concurrent jobs", cfg.Workers)
	if err := workerService.Run(ctx); err != nil {
		log.Fatal(err)
	}
}
