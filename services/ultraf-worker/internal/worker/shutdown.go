package worker

import "context"

type Shutdown struct {
	Done chan struct{}
}

func NewShutdown() *Shutdown {
	return &Shutdown{Done: make(chan struct{})}
}

func (s *Shutdown) Request() {
	select {
	case <-s.Done:
	default:
		close(s.Done)
	}
}

func (s *Shutdown) Wait(ctx context.Context) error {
	select {
	case <-s.Done:
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}
