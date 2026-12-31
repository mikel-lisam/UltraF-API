package tests

import (
	"context"
	"testing"
	"time"

	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/config"
	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/queue"
	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/worker"
)

func TestWorkerStopsOnCancellation(t *testing.T) {
	cfg := config.FromEnv()
	cfg.Workers = 1
	consumer := queue.NewConsumer(queue.NewClient("memory://test"))
	service := worker.New(cfg, consumer)
	ctx, cancel := context.WithCancel(context.Background())
	done := make(chan struct{})
	go func() { _ = service.Run(ctx); close(done) }()
	cancel()
	select {
	case <-done:
	case <-time.After(time.Second):
		t.Fatal("worker did not stop")
	}
}
