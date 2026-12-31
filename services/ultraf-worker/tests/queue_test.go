package tests

import (
	"context"
	"testing"

	"github.com/mikeledusei/UltraF-API/services/ultraf-worker/internal/queue"
)

func TestQueuePushPop(t *testing.T) {
	client := queue.NewClient("memory://test")
	ctx := context.Background()
	if err := client.Push(ctx, queue.Item{ID: "one"}); err != nil {
		t.Fatal(err)
	}
	item, ok := client.Pop(ctx)
	if !ok || item.ID != "one" {
		t.Fatalf("unexpected item: %#v, %v", item, ok)
	}
}
