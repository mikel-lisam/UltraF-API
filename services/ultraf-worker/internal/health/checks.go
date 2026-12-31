package health

import (
	"context"
	"net/http"
)

type Checker struct {
	Checks map[string]func(context.Context) error
}

func NewChecker() *Checker {
	return &Checker{Checks: make(map[string]func(context.Context) error)}
}

func (c *Checker) Register(name string, check func(context.Context) error) {
	c.Checks[name] = check
}

func (c *Checker) Run(ctx context.Context) error {
	for _, check := range c.Checks {
		if err := check(ctx); err != nil {
			return err
		}
	}
	return nil
}

func Serve(ctx context.Context, address string) {
	mux := http.NewServeMux()
	mux.HandleFunc("/health", func(writer http.ResponseWriter, request *http.Request) {
		writer.Header().Set("Content-Type", "application/json")
		writer.WriteHeader(http.StatusOK)
		_, _ = writer.Write([]byte(`{"status":"ok"}`))
	})
	server := &http.Server{Addr: address, Handler: mux}
	go func() {
		<-ctx.Done()
		_ = server.Shutdown(context.Background())
	}()
	_ = server.ListenAndServe()
}
