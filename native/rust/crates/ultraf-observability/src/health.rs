#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Health {
    Healthy,
    Degraded,
    Unhealthy,
}

pub fn status(healthy_checks: usize, total_checks: usize) -> Health {
    if total_checks == 0 || healthy_checks == total_checks {
        Health::Healthy
    } else if healthy_checks == 0 {
        Health::Unhealthy
    } else {
        Health::Degraded
    }
}
