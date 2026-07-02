const canvas = document.querySelector('#game-board');
const ctx = canvas.getContext('2d');
const scoreElement = document.querySelector('#score');
const bestScoreElement = document.querySelector('#best-score');
const statusElement = document.querySelector('#status');
const startButton = document.querySelector('#start-button');
const pauseButton = document.querySelector('#pause-button');
const restartButton = document.querySelector('#restart-button');
const directionButtons = document.querySelectorAll('.direction');

const tileCount = 20;
const tileSize = canvas.width / tileCount;
const initialSnake = [
  { x: 9, y: 10 },
  { x: 8, y: 10 },
  { x: 7, y: 10 },
];

let snake;
let food;
let direction;
let nextDirection;
let score;
let bestScore = Number(localStorage.getItem('snake-best-score') || 0);
let gameTimer;
let isRunning = false;
let isPaused = false;

bestScoreElement.textContent = bestScore;
resetGame();

document.addEventListener('keydown', handleKeydown);
startButton.addEventListener('click', startGame);
pauseButton.addEventListener('click', togglePause);
restartButton.addEventListener('click', () => {
  resetGame();
  startGame();
});
directionButtons.forEach((button) => {
  button.addEventListener('click', () => setDirection(button.dataset.direction));
});

function resetGame() {
  clearTimeout(gameTimer);
  snake = initialSnake.map((segment) => ({ ...segment }));
  direction = { x: 1, y: 0 };
  nextDirection = { x: 1, y: 0 };
  score = 0;
  isRunning = false;
  isPaused = false;
  food = createFood();
  scoreElement.textContent = score;
  statusElement.textContent = '准备开始';
  startButton.disabled = false;
  pauseButton.disabled = true;
  pauseButton.textContent = '暂停';
  draw();
}

function startGame() {
  if (isRunning) {
    return;
  }

  isRunning = true;
  isPaused = false;
  startButton.disabled = true;
  pauseButton.disabled = false;
  statusElement.textContent = '游戏中';
  scheduleNextTick();
}

function togglePause() {
  if (!isRunning) {
    return;
  }

  isPaused = !isPaused;
  pauseButton.textContent = isPaused ? '继续' : '暂停';
  statusElement.textContent = isPaused ? '已暂停' : '游戏中';

  if (!isPaused) {
    scheduleNextTick();
  }
}

function scheduleNextTick() {
  clearTimeout(gameTimer);

  if (!isRunning || isPaused) {
    return;
  }

  const speed = Math.max(70, 150 - Math.floor(score / 50) * 10);
  gameTimer = setTimeout(() => {
    update();
    draw();
    scheduleNextTick();
  }, speed);
}

function update() {
  direction = nextDirection;
  const head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };

  if (isCollision(head)) {
    endGame();
    return;
  }

  snake.unshift(head);

  if (head.x === food.x && head.y === food.y) {
    score += 10;
    scoreElement.textContent = score;
    updateBestScore();
    food = createFood();
  } else {
    snake.pop();
  }
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawFood();
  drawSnake();
}

function drawSnake() {
  snake.forEach((segment, index) => {
    const gradient = ctx.createLinearGradient(
      segment.x * tileSize,
      segment.y * tileSize,
      (segment.x + 1) * tileSize,
      (segment.y + 1) * tileSize,
    );
    gradient.addColorStop(0, index === 0 ? '#e8fff4' : '#59f0a7');
    gradient.addColorStop(1, index === 0 ? '#59f0a7' : '#16b86d');

    ctx.fillStyle = gradient;
    roundRect(segment.x * tileSize + 2, segment.y * tileSize + 2, tileSize - 4, tileSize - 4, 7);
  });
}

function drawFood() {
  const centerX = food.x * tileSize + tileSize / 2;
  const centerY = food.y * tileSize + tileSize / 2;

  ctx.fillStyle = '#ff5f7e';
  ctx.shadowColor = '#ff5f7e';
  ctx.shadowBlur = 18;
  ctx.beginPath();
  ctx.arc(centerX, centerY, tileSize * 0.34, 0, Math.PI * 2);
  ctx.fill();
  ctx.shadowBlur = 0;

  ctx.fillStyle = '#ffd166';
  ctx.beginPath();
  ctx.arc(centerX - 3, centerY - 4, tileSize * 0.09, 0, Math.PI * 2);
  ctx.fill();
}

function roundRect(x, y, width, height, radius) {
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.arcTo(x + width, y, x + width, y + height, radius);
  ctx.arcTo(x + width, y + height, x, y + height, radius);
  ctx.arcTo(x, y + height, x, y, radius);
  ctx.arcTo(x, y, x + width, y, radius);
  ctx.closePath();
  ctx.fill();
}

function createFood() {
  let newFood;

  do {
    newFood = {
      x: Math.floor(Math.random() * tileCount),
      y: Math.floor(Math.random() * tileCount),
    };
  } while (snake.some((segment) => segment.x === newFood.x && segment.y === newFood.y));

  return newFood;
}

function isCollision(head) {
  const hitWall = head.x < 0 || head.x >= tileCount || head.y < 0 || head.y >= tileCount;
  const hitSelf = snake.some((segment) => segment.x === head.x && segment.y === head.y);

  return hitWall || hitSelf;
}

function setDirection(newDirection) {
  const directionMap = {
    up: { x: 0, y: -1 },
    down: { x: 0, y: 1 },
    left: { x: -1, y: 0 },
    right: { x: 1, y: 0 },
  };
  const requestedDirection = directionMap[newDirection];

  if (!requestedDirection) {
    return;
  }

  const isOpposite = requestedDirection.x + direction.x === 0 && requestedDirection.y + direction.y === 0;
  if (!isOpposite) {
    nextDirection = requestedDirection;
  }
}

function handleKeydown(event) {
  const keyDirectionMap = {
    ArrowUp: 'up',
    KeyW: 'up',
    ArrowDown: 'down',
    KeyS: 'down',
    ArrowLeft: 'left',
    KeyA: 'left',
    ArrowRight: 'right',
    KeyD: 'right',
  };

  if (event.code === 'Space') {
    event.preventDefault();
    togglePause();
    return;
  }

  const newDirection = keyDirectionMap[event.code];
  if (newDirection) {
    event.preventDefault();
    setDirection(newDirection);
  }
}

function updateBestScore() {
  if (score <= bestScore) {
    return;
  }

  bestScore = score;
  localStorage.setItem('snake-best-score', bestScore);
  bestScoreElement.textContent = bestScore;
}

function endGame() {
  clearTimeout(gameTimer);
  isRunning = false;
  statusElement.textContent = '游戏结束';
  startButton.disabled = true;
  pauseButton.disabled = true;
  pauseButton.textContent = '暂停';
}
