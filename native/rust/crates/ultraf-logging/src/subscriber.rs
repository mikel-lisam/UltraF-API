use crate::event::Event;
use std::sync::mpsc::Sender;

pub struct Subscriber {
    pub sender: Sender<Event>,
}

impl Subscriber {
    pub fn publish(&self, event: Event) {
        let _ = self.sender.send(event);
    }
}
