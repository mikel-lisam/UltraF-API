package worker

import (
	"context"
	"log"
	"sync"

	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/config"
	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/queue"
)

type Worker struct {
	config   config.Config
	consumer *queue.Consumer
	wg       sync.WaitGroup
}

func New(cfg config.Config, consumer *queue.Consumer) *Worker {
	return &Worker{config: cfg, consumer: consumer}
}

func (w *Worker) Run(ctx context.Context) error {
	for i := 0; i < w.config.Workers; i++ {
		w.wg.Add(1)
		go func(id int) {
			defer w.wg.Done()
			log.Printf("worker %d started", id)
			w.consume(ctx)
		}(i)
	}
	<-ctx.Done()
	w.wg.Wait()
	return nil
}

func (w *Worker) consume(ctx context.Context) {
	for {
		select {
		case <-ctx.Done():
			return
		default:
			item, ok := w.consumer.Next(ctx)
			if !ok {
				return
			}
			if err := w.consumer.Execute(ctx, item); err != nil {
				log.Printf("job failed: %v", err)
			}
		}
	}
}
