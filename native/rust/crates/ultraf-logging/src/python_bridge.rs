use crate::event::Event;

pub fn event_to_dict(event: &Event) -> Vec<(String, String)> {
    std::iter::once(("message".into(), event.message.clone()))
        .chain(event.fields.clone())
        .collect()
}
