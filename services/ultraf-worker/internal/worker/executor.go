package worker

import "context"

type Job struct {
	ID      string
	Payload []byte
}

type Executor interface {
	Execute(context.Context, Job) error
}

type ExecutorFunc func(context.Context, Job) error

func (fn ExecutorFunc) Execute(ctx context.Context, job Job) error {
	return fn(ctx, job)
}
