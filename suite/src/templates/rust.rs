#![no_std]
include!("math.rs");
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {loop{}}
/// Safety: requires a valid aligned Solana loader input buffer.
#[no_mangle]
pub unsafe extern "C" fn entrypoint(p:*mut u8)->u64 {
    let load=|i|p.add(i).cast::<u64>().read_unaligned();
    if load(0)!=1 || *p.add(10)!=1 || load(88)!=16 || load(96)!=42 || load(10360)!=33 || *p.add(10368)!=1{return 1}
    for i in 0..4 {if load(48+8*i)!=load(10401+8*i){return 2}}
    if let Some(value)=evaluate(load(10369),load(10377),load(10385),load(10393),load(104)){
        p.add(104).cast::<u64>().write(value);
        0
    } else {3}
}
