.data
v_a: .word 0
v_b: .word 0
v_c: .word 0
v_d: .word 0

.text
.globl main
main:
    li $t0, 2
    li $t1, 3
    li $t2, 4
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    sw $t0, v_a
    li $t0, 2
    li $t1, 3
    addu $t0, $t0, $t1
    li $t1, 4
    mul $t0, $t0, $t1
    sw $t0, v_b
    li $t0, 10
    li $t1, 3
    subu $t0, $t0, $t1
    li $t1, 2
    subu $t0, $t0, $t1
    sw $t0, v_c
    li $t0, 0
    li $t1, 5
    subu $t0, $t0, $t1
    sw $t0, v_d
    lw $t0, v_a
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_b
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_c
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_d
    lw $t1, v_a
    mul $t0, $t0, $t1
    lw $t1, v_b
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 1
    li $t1, 2
    addu $t0, $t0, $t1
    li $t1, 3
    li $t2, 4
    addu $t1, $t1, $t2
    mul $t0, $t0, $t1
    li $t1, 6
    li $t2, 2
    mul $t1, $t1, $t2
    subu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
