// Floating animation for background shapes
let shape1 = document.querySelector('.shape1');
let shape2 = document.querySelector('.shape2');
let angle = 0;

function animateShapes() {
    angle += 0.5;
    shape1.style.transform = `translateY(${Math.sin(angle/30)*20}px) rotate(${angle}deg)`;
    shape2.style.transform = `translateY(${Math.cos(angle/40)*25}px) rotate(${-angle}deg)`;
    requestAnimationFrame(animateShapes);
}

animateShapes();

