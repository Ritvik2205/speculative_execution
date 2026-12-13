from oracle.translate import asm
from oracle.translate.revizor_inputs import INPUT_REGISTERS, prologue, wrap


def test_prologue_assembles_and_loads_every_input_register():
    p = prologue()
    assert asm.assemble(p).ok
    for r in INPUT_REGISTERS:
        assert f", %{r}\n" in p
    for fixed in ("r14", "rsp", "rbp"):
        assert f"%{fixed}" not in p


def test_flags_set_before_register_loads():
    lines = [l.strip() for l in prologue().splitlines()]
    cmp_at = next(i for i, l in enumerate(lines) if l.startswith("cmpq"))
    rax_loads = [i for i, l in enumerate(lines) if l.startswith("movq") and l.endswith("%rax")]
    assert rax_loads[-1] > cmp_at          # rax gets its own input after the flag compare


def test_wrap_keeps_program_text():
    prog = ".Lbb_0_0:\n\tnop\n"
    assert wrap(prog).endswith(prog)
