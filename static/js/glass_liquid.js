/**
 * Glass and Liquid UI Animation Effects
 * Enhances the UI with dynamic animations and interactive effects
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize glass effect on cards
    initGlassEffects();
    
    // Initialize liquid blob animations
    initLiquidBlobs();
    
    // Add hover effects to buttons
    initButtonEffects();
    
    // Add scroll animations
    initScrollAnimations();
    
    // Add ripple effect to clickable elements
    initRippleEffect();
});

/**
 * Initialize glass effects with parallax movement
 */
function initGlassEffects() {
    const glassElements = document.querySelectorAll('.glass');
    
    document.addEventListener('mousemove', function(e) {
        const mouseX = e.clientX;
        const mouseY = e.clientY;
        
        glassElements.forEach(element => {
            const rect = element.getBoundingClientRect();
            const elementCenterX = rect.left + rect.width / 2;
            const elementCenterY = rect.top + rect.height / 2;
            
            const distanceX = mouseX - elementCenterX;
            const distanceY = mouseY - elementCenterY;
            
            // Only apply effect if mouse is relatively close to the element
            const distance = Math.sqrt(distanceX * distanceX + distanceY * distanceY);
            const maxDistance = Math.max(window.innerWidth, window.innerHeight) / 2;
            
            if (distance < maxDistance) {
                const strength = 0.01 * (1 - distance / maxDistance);
                const moveX = distanceX * strength;
                const moveY = distanceY * strength;
                
                element.style.transform = `translate(${moveX}px, ${moveY}px)`;
                element.style.boxShadow = `
                    ${-moveX * 0.5}px ${-moveY * 0.5}px 20px rgba(255, 255, 255, 0.05),
                    ${moveX * 0.5}px ${moveY * 0.5}px 20px rgba(0, 0, 0, 0.1)
                `;
            }
        });
    });
    
    // Reset transforms when mouse leaves
    document.addEventListener('mouseleave', function() {
        glassElements.forEach(element => {
            element.style.transform = 'translate(0, 0)';
            element.style.boxShadow = '';
        });
    });
}

/**
 * Initialize liquid blob animations with dynamic movement
 */
function initLiquidBlobs() {
    const blobs = document.querySelectorAll('.liquid-blob');
    
    // Random movement for blobs
    blobs.forEach((blob, index) => {
        // Set initial random positions
        const randomX = Math.random() * 10 - 5;
        const randomY = Math.random() * 10 - 5;
        
        // Create animation with random movement
        setInterval(() => {
            const newX = Math.random() * 20 - 10;
            const newY = Math.random() * 20 - 10;
            
            blob.style.transform = `translate(${randomX + newX}px, ${randomY + newY}px)`;
        }, 3000 + index * 500); // Stagger the animations
    });
    
    // Parallax effect for blobs
    document.addEventListener('mousemove', function(e) {
        const mouseX = e.clientX / window.innerWidth;
        const mouseY = e.clientY / window.innerHeight;
        
        blobs.forEach((blob, index) => {
            const depth = (index + 1) * 20;
            const moveX = (mouseX - 0.5) * depth;
            const moveY = (mouseY - 0.5) * depth;
            
            blob.style.transform = `translate(${moveX}px, ${moveY}px)`;
        });
    });
}

/**
 * Add hover effects to buttons
 */
function initButtonEffects() {
    const buttons = document.querySelectorAll('.btn');
    
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-3px)';
            this.style.boxShadow = '0 10px 20px rgba(0, 0, 0, 0.1)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = '';
            this.style.boxShadow = '';
        });
    });
}

/**
 * Add scroll animations to elements
 */
function initScrollAnimations() {
    const animatedElements = document.querySelectorAll('.card, .table-container, .btn');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1
    });
    
    animatedElements.forEach(element => {
        observer.observe(element);
    });
}

/**
 * Add ripple effect to clickable elements
 */
function initRippleEffect() {
    const buttons = document.querySelectorAll('.btn, .nav-link');
    
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const ripple = document.createElement('span');
            ripple.classList.add('ripple');
            ripple.style.left = `${x}px`;
            ripple.style.top = `${y}px`;
            
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
    
    // Add CSS for ripple effect
    const style = document.createElement('style');
    style.textContent = `
        .btn, .nav-link {
            position: relative;
            overflow: hidden;
        }
        
        .ripple {
            position: absolute;
            background: rgba(255, 255, 255, 0.3);
            border-radius: 50%;
            transform: scale(0);
            animation: ripple 0.6s linear;
            pointer-events: none;
        }
        
        @keyframes ripple {
            to {
                transform: scale(4);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);
}

/**
 * Add animation to stats counters
 */
function animateCounters() {
    const counters = document.querySelectorAll('#totalCirculars, #highPriority, #pendingReview, #completed');
    
    counters.forEach(counter => {
        const target = parseInt(counter.innerText);
        let count = 0;
        const duration = 1000; // ms
        const frameDuration = 1000 / 60; // 60fps
        const totalFrames = Math.round(duration / frameDuration);
        const increment = target / totalFrames;
        
        const animation = setInterval(() => {
            count += increment;
            if (count >= target) {
                counter.innerText = target;
                clearInterval(animation);
            } else {
                counter.innerText = Math.floor(count);
            }
        }, frameDuration);
    });
}

// Call counter animation when stats are updated
if (typeof updateStats === 'function') {
    const originalUpdateStats = updateStats;
    updateStats = function() {
        originalUpdateStats();
        setTimeout(animateCounters, 100);
    };
    
    // Initial animation
    setTimeout(animateCounters, 500);
}
