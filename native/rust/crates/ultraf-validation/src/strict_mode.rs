#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum StrictMode {
    Permissive,
    Strict,
}

pub fn allows_extra(mode: StrictMode, known: bool) -> bool {
    mode == StrictMode::Permissive || known
}
