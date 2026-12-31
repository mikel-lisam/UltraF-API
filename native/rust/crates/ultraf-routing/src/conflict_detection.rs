use crate::route::Route;

pub fn detect_conflicts(routes: &[Route]) -> Vec<(String, String)> {
    let mut conflicts = Vec::new();
    for (index, left) in routes.iter().enumerate() {
        for right in &routes[index + 1..] {
            if left.path == right.path
                && left
                    .methods
                    .iter()
                    .any(|method| right.methods.contains(method))
            {
                conflicts.push((left.path.clone(), right.path.clone()));
            }
        }
    }
    conflicts
}
