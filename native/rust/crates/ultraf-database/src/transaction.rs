#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TransactionState {
    Active,
    Committed,
    RolledBack,
}

#[derive(Debug)]
pub struct Transaction {
    pub state: TransactionState,
}

impl Transaction {
    pub fn new() -> Self {
        Self {
            state: TransactionState::Active,
        }
    }
    pub fn commit(&mut self) {
        self.state = TransactionState::Committed;
    }
    pub fn rollback(&mut self) {
        self.state = TransactionState::RolledBack;
    }
}

impl Default for Transaction {
    fn default() -> Self {
        Self::new()
    }
}
