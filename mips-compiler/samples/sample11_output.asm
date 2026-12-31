.data
v_a: .word 0:6
v_day: .word 0
v_neg: .word 0
v_big: .word 0
f4_area_w: .word 0
f4_area_h: .word 0

.text
.globl main
main:
    li $t0, 24
    li $t1, 60
    mul $t0, $t0, $t1
    li $t1, 60
    mul $t0, $t0, $t1
    sw $t0, v_day
    li $t0, 3
    li $t1, 5
    li $t2, 2
    mul $t1, $t1, $t2
    subu $t0, $t0, $t1
    sw $t0, v_neg
    li $t0, 2147483647
    li $t1, 1
    addu $t0, $t0, $t1
    sw $t0, v_big
    lw $t0, v_day
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_neg
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_big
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
    li $t1, 2
    li $t2, 3
    addu $t1, $t1, $t2
    sll $t1, $t1, 2
    la $t2, v_a
    addu $t1, $t1, $t2
    sw $t0, 0($t1)
    li $t0, 10
    li $t1, 5
    subu $t0, $t0, $t1
    sll $t0, $t0, 2
    la $t1, v_a
    addu $t0, $t0, $t1
    lw $t0, 0($t0)
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $t0, 2
    li $t1, 3
    mul $t0, $t0, $t1
    li $t1, 4
    li $t2, 1
    addu $t1, $t1, $t2
    move $a0, $t0
    move $a1, $t1
    jal fn_area
    move $t0, $v0
    move $a0, $t0
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    lw $t0, v_neg
    li $t1, 2
    li $t2, 4
    subu $t1, $t1, $t2
    bge $t0, $t1, L1
    li $t0, 100
    li $t1, 2
    mul $t0, $t0, $t1
    li $t1, 1
    addu $t0, $t0, $t1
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
main_exit:
    li $v0, 10
    syscall
fn_area:
    addi $sp, $sp, -4
    sw $ra, 0($sp)
    sw $a0, f4_area_w
    sw $a1, f4_area_h
    lw $t0, f4_area_w
    lw $t1, f4_area_h
    mul $t0, $t0, $t1
    li $t1, 10
    li $t2, 10
    mul $t1, $t1, $t2
    addu $t0, $t0, $t1
    move $v0, $t0
    j end_area
    li $v0, 0
end_area:
    lw $ra, 0($sp)
    addi $sp, $sp, 4
    jr $ra
