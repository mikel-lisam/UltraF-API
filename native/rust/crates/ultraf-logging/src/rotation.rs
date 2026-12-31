use std::path::{Path, PathBuf};

pub fn rotated_path(directory: &Path, index: usize) -> PathBuf {
    directory.join(format!("ultraf-{}.log", index))
}
