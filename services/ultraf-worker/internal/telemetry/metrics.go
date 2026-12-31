package telemetry

import "sync"

type Metrics struct {
	mu     sync.Mutex
	values map[string]int64
}

func NewMetrics() *Metrics {
	return &Metrics{values: make(map[string]int64)}
}

func (m *Metrics) Increment(name string, value int64) {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.values[name] += value
}

func (m *Metrics) Get(name string) int64 {
	m.mu.Lock()
	defer m.mu.Unlock()
	return m.values[name]
}
