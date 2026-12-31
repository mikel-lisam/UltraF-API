package queue

import (
	"context"
	"sync"
)

type Item struct {
	ID      string
	Payload []byte
}

type Client struct {
	URL    string
	mu     sync.Mutex
	items  []Item
}

func NewClient(url string) *Client {
	return &Client{URL: url}
}

func (c *Client) Push(ctx context.Context, item Item) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	select {
	case <-ctx.Done():
		return ctx.Err()
	default:
		c.items = append(c.items, item)
		return nil
	}
}

func (c *Client) Pop(ctx context.Context) (Item, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	select {
	case <-ctx.Done():
		return Item{}, false
	default:
		if len(c.items) == 0 {
			return Item{}, false
		}
		item := c.items[0]
		c.items = c.items[1:]
		return item, true
	}
}
