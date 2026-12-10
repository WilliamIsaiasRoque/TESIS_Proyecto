<?php
function evaluar($a, $b, $c) {
    if ($a > $b) {
        return 1;
    }
    for ($i = 0; $i < $c; $i++) {
        if ($i == 2) {
            return 2;
        }
    }
    return 0;
}

function sumar($a, $b) {
    return $a + $b;
}
