package tests

import (
	"context"
	"testing"
	"time"

	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/worker"
)

func TestShutdown(t *testing.T) {
	shutdown := worker.NewShutdown()
	shutdown.Request()
	ctx, cancel := context.WithTimeout(context.Background(), time.Second)
	defer cancel()
	if err := shutdown.Wait(ctx); err != nil {
		t.Fatal(err)
	}
}
