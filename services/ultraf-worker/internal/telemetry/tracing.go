package telemetry

import "time"

type Span struct {
	Name      string
	TraceID   string
	StartedAt time.Time
}

func StartSpan(name, traceID string) *Span {
	return &Span{Name: name, TraceID: traceID, StartedAt: time.Now()}
}

func (s *Span) Duration() time.Duration {
	return time.Since(s.StartedAt)
}
