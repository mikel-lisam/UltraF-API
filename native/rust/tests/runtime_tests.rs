use ultraf_runtime::runtime::Runtime;

#[test]
fn runtime_starts_with_workers_and_without_shutdown() {
    let runtime = Runtime::new(2);
    assert_eq!(runtime.workers.len(), 2);
    assert!(!runtime.is_shutdown());
}
