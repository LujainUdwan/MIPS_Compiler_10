.data
v_a: .word 0
v_b: .word 0
v_count: .word 0

.text
.globl main
main:
    li $t0, 3
    sw $t0, v_a
    li $t0, 7
    sw $t0, v_b
    li $t0, 0
    sw $t0, v_count
    lw $t0, v_a
    lw $t1, v_b
    bge $t0, $t1, L1
    li $t0, 1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    j L2
L1:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L2:
    lw $t0, v_a
    lw $t1, v_b
    ble $t0, $t1, L3
    li $t0, 1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    j L4
L3:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L4:
    lw $t0, v_a
    li $t1, 3
    bgt $t0, $t1, L5
    li $t0, 1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    j L6
L5:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L6:
    lw $t0, v_a
    lw $t1, v_b
    blt $t0, $t1, L7
    li $t0, 1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    j L8
L7:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L8:
    lw $t0, v_a
    lw $t1, v_b
    bne $t0, $t1, L9
    li $t0, 1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    j L10
L9:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L10:
    lw $t0, v_a
    lw $t1, v_b
    beq $t0, $t1, L11
    li $t0, 1
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    j L12
L11:
    li $t0, 0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
L12:
    lw $t0, v_a
    lw $t1, v_a
    bge $t0, $t1, L13
    lw $t0, v_count
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_count
L13:
    lw $t0, v_a
    lw $t1, v_a
    ble $t0, $t1, L14
    lw $t0, v_count
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_count
L14:
    lw $t0, v_a
    lw $t1, v_a
    bgt $t0, $t1, L15
    lw $t0, v_count
    li $t1, 10
    addu $t0, $t0, $t1
    sw $t0, v_count
L15:
    lw $t0, v_a
    lw $t1, v_a
    blt $t0, $t1, L16
    lw $t0, v_count
    li $t1, 10
    addu $t0, $t0, $t1
    sw $t0, v_count
L16:
    lw $t0, v_a
    lw $t1, v_a
    bne $t0, $t1, L17
    lw $t0, v_count
    li $t1, 10
    addu $t0, $t0, $t1
    sw $t0, v_count
L17:
    lw $t0, v_a
    lw $t1, v_a
    beq $t0, $t1, L18
    lw $t0, v_count
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_count
L18:
    lw $t0, v_count
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
main_exit:
    li $v0, 10
    syscall
