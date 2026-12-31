use ultraf_logging::{event::Event, formatter::Formatter};

#[test]
fn events_are_formatted() {
    let event = Event::info("started");
    assert_eq!(Formatter::format(&event), "[INFO] started");
}
