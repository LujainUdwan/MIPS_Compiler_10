.data
v_unused: .word 0
v_x: .word 0
f4_sign_n: .word 0

.text
.globl main
main:
    li $t0, 42
    sw $t0, v_unused
    li $t0, 1
    sw $t0, v_x
    li $t0, 6
    sw $t0, v_x
    li $t0, 0
    lw $t1, v_x
    subu $t0, $t0, $t1
    move $a0, $t0
    jal fn_sign
    move $t0, $v0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_x
    li $t1, 6
    subu $t0, $t0, $t1
    move $a0, $t0
    jal fn_sign
    move $t0, $v0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_x
    move $a0, $t0
    jal fn_sign
    move $t0, $v0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
fn_sign:
    addi $sp, $sp, -4
    sw $ra, 0($sp)
    sw $a0, f4_sign_n
    lw $t0, f4_sign_n
    li $t1, 0
    bge $t0, $t1, L1
    li $t0, 0
    li $t1, 1
    subu $t0, $t0, $t1
    move $v0, $t0
    j fn_sign_end
L1:
    lw $t0, f4_sign_n
    li $t1, 0
    bne $t0, $t1, L2
    li $t0, 0
    move $v0, $t0
    j fn_sign_end
L2:
    li $t0, 1
    move $v0, $t0
    j fn_sign_end
    li $t0, 999
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $v0, 0
fn_sign_end:
    lw $ra, 0($sp)
    addi $sp, $sp, 4
    jr $ra
