#![no_std]
include!("math.rs");
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {loop{}}
/// Safety: requires a valid aligned Solana loader input buffer.
#[no_mangle]
pub unsafe extern "C" fn entrypoint(p:*mut u8)->u64 {
    let load=|i|p.add(i).cast::<u64>().read_unaligned();
    if load(0)!=1 || *p.add(9)!=1 || *p.add(10)!=1 || load(88)!=40 || load(96)!=42 || load(10384)!=33 || *p.add(10392)!=1{return 1}
    for i in 0..4 {if load(48+8*i)!=load(10425+8*i){return 2}}
    if let Some(value)=evaluate(load(10393),load(10401),load(10409),load(10417),core::array::from_fn(|i|load(104+8*i))){
        for (i,v) in value.iter().enumerate(){p.add(104+8*i).cast::<u64>().write(*v);}
        0
    } else {3}
}
