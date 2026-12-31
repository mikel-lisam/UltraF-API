package queue

import "time"

type RetryPolicy struct {
	Attempts int
	Backoff  time.Duration
}

func (p RetryPolicy) Delay(attempt int) time.Duration {
	if attempt < 1 {
		attempt = 1
	}
	return p.Backoff * time.Duration(attempt)
}

func (p RetryPolicy) CanRetry(attempt int) bool {
	return attempt < p.Attempts
}
