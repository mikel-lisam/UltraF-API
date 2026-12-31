package telemetry

import "log"

func Log(message string, fields ...any) {
	log.Printf(message+" %v", append([]any{}, fields...)...)
}
