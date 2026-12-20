use solana_address::Address;
use solana_keypair::Keypair;
use solana_signer::Signer;
fn main() {
    for i in 0..=255u8 {
        let key = Keypair::new_from_array([i; 32]).pubkey();
        let (_, b) =
            Address::find_program_address(&[b"vault", key.as_ref()], &Address::from([43; 32]));
        if b < 250 {
            println!("{i} {b}");
            break;
        }
    }
}
