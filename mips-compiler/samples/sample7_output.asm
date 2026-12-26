.data
v_a: .word 0
v_b: .word 0
v_first: .word 0
v_second: .word 0

.text
.globl main
main:
    li $t0, 4
    sw $t0, v_a
    li $t0, 6
    sw $t0, v_b
    sw $zero, v_first
    sw $zero, v_second
    lw $t0, v_a
    lw $t1, v_b
    mul $t0, $t0, $t1
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_first
    lw $t0, v_a
    lw $t1, v_b
    mul $t0, $t0, $t1
    li $t1, 2
    addu $t0, $t0, $t1
    sw $t0, v_second
    lw $t0, v_first
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_second
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_a
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_a
    lw $t0, v_a
    lw $t1, v_b
    mul $t0, $t0, $t1
    li $t1, 2
    addu $t0, $t0, $t1
    sw $t0, v_second
    lw $t0, v_second
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_a
    lw $t1, v_b
    addu $t0, $t0, $t1
    lw $t1, v_a
    lw $t2, v_b
    addu $t1, $t1, $t2
    mul $t0, $t0, $t1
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
    addu $t0, $t0, $t1
    li $t1, 4
    addu $t0, $t0, $t1
    li $t1, 5
    addu $t0, $t0, $t1
    li $t1, 6
    addu $t0, $t0, $t1
    li $t1, 7
    addu $t0, $t0, $t1
    li $t1, 8
    addu $t0, $t0, $t1
    li $t1, 9
    addu $t0, $t0, $t1
    li $t1, 10
    addu $t0, $t0, $t1
    li $t1, 11
    addu $t0, $t0, $t1
    li $t1, 12
    addu $t0, $t0, $t1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
