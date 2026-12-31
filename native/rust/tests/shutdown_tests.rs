use ultraf_runtime::shutdown::Shutdown;

#[test]
fn shutdown_signal_is_observable() {
    let shutdown = Shutdown::default();
    assert!(!shutdown.is_requested());
    shutdown.request();
    assert!(shutdown.is_requested());
}
