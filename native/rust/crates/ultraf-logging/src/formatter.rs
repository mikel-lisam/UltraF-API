use crate::event::Event;

pub struct Formatter;

impl Formatter {
    pub fn format(event: &Event) -> String {
        format!("[{}] {}", event.level, event.message)
    }
    pub fn json(event: &Event) -> String {
        format!(
            "{{\"level\":\"{}\",\"message\":\"{}\"}}",
            event.level, event.message
        )
    }
}
