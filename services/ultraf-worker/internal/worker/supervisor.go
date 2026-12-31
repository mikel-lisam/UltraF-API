package worker

import (
	"context"
	"time"
)

type Supervisor struct {
	RestartDelay time.Duration
}

func (s *Supervisor) ShouldRestart(ctx context.Context) bool {
	if ctx.Err() != nil {
		return false
	}
	timer := time.NewTimer(s.RestartDelay)
	defer timer.Stop()
	select {
	case <-ctx.Done():
		return false
	case <-timer.C:
		return true
	}
}
