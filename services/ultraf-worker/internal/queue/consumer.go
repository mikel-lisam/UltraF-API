package queue

import (
	"context"
	"fmt"
)

type Consumer struct {
	client *Client
}

func NewConsumer(client *Client) *Consumer {
	return &Consumer{client: client}
}

func (c *Consumer) Next(ctx context.Context) (Item, bool) {
	return c.client.Pop(ctx)
}

func (c *Consumer) Execute(ctx context.Context, item Item) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if len(item.ID) == 0 {
		return fmt.Errorf("job ID is required")
	}
	return nil
}
