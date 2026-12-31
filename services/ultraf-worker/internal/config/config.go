package config

import (
	"os"
	"strconv"
	"time"
)

type Config struct {
	QueueURL      string
	Workers       int
	HealthAddress string
	ShutdownTimeout time.Duration
	RetryAttempts int
	RetryBackoff  time.Duration
}

func FromEnv() Config {
	return Config{
		QueueURL:        env("ULTRAF_QUEUE_URL", "memory://default"),
		Workers:         envInt("ULTRAF_WORKERS", 1),
		HealthAddress:   env("ULTRAF_HEALTH_ADDRESS", ":8081"),
		ShutdownTimeout: envDuration("ULTRAF_SHUTDOWN_TIMEOUT", 30*time.Second),
		RetryAttempts:   envInt("ULTRAF_RETRY_ATTEMPTS", 3),
		RetryBackoff:    envDuration("ULTRAF_RETRY_BACKOFF", 100*time.Millisecond),
	}
}

func env(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}

func envInt(key string, fallback int) int {
	value, err := strconv.Atoi(os.Getenv(key))
	if err != nil || value < 1 {
		return fallback
	}
	return value
}

func envDuration(key string, fallback time.Duration) time.Duration {
	value, err := time.ParseDuration(os.Getenv(key))
	if err != nil || value <= 0 {
		return fallback
	}
	return value
}
