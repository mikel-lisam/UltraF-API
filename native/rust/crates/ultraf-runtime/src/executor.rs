use std::sync::mpsc;

pub struct Executor;

impl Executor {
    pub fn run<F>(task: F) -> mpsc::Receiver<()>
    where
        F: FnOnce() + Send + 'static,
    {
        let (sender, receiver) = mpsc::channel();
        let _ = std::thread::spawn(move || {
            task();
            let _ = sender.send(());
        });
        receiver
    }
}
