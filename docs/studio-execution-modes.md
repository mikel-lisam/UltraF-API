# Studio execution modes

Native execution invokes an UltraF application in process. Browser execution is opt-in and uses an isolated HTTP client with destination allowlists and response limits.

Browser execution is disabled by default. Enable it only after reviewing `ExecutionPolicy`, `Allowlist`, timeout, credential, and response-size settings.
