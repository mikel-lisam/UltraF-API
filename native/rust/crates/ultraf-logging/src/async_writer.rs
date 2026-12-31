use std::sync::mpsc::{self, Receiver};
use crate::event::Event;

pub fn writer() -> (Receiver<Event>, impl Fn(Event)) {
    let (sender, receiver) = mpsc::channel();
    (receiver, move |event| { let _ = sender.send(event); })
}
