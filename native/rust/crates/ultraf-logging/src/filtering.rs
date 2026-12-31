use crate::event::Event;

pub fn allows(event: &Event, minimum_level: &str) -> bool {
    event.level.as_str() >= minimum_level
}
