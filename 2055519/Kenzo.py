from pygame import *
from random import randint
import pygame

font.init()
font1 = font.Font(None, 80)
win = font1.render('YOU WIN!', True, (128, 0, 0))
lose = font1.render('YOU LOSE', True, (180, 0, 0))

font2 = font.Font(None, 36)

mixer.init()
mixer.music.load('maniac.mp3')
mixer.music.play()
fire_sound = mixer.Sound('shot.mp3')

img_back = "china.jpg"
img_bullet = "bullet.png"
img_hero = "umbr.png"
img_enemy = "19.png"
img_boss = "virus2.png"
img_enemy3 = "virus3.png"
img_enemy4 = "virus5.png"
img_realboss = "bat.png"

score = 0
goal = 30
lost = 0
max_lost = 3

# ---------------- BOSS SYSTEM ----------------
boss_hp = 100
boss_spawned = False
# ---------------------------------------------

class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        sprite.Sprite.__init__(self)
        self.image = transform.scale(image.load(player_image), (size_x, size_y))
        self.speed = player_speed
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))

class Player(GameSprite):
    def update(self):
        keys = key.get_pressed()
        if keys[K_LEFT] and self.rect.x > -40:
            self.rect.x -= self.speed
        if keys[K_RIGHT] and self.rect.x < win_width - 100:
            self.rect.x += self.speed
        if keys[K_UP] and self.rect.y > 5:
            self.rect.y -= self.speed
        if keys[K_DOWN] and self.rect.y < win_height - 100:
            self.rect.y += self.speed
    
    def fire(self):
        bullet = Bullet(img_bullet, self.rect.centerx, self.rect.top, 15, 20, -15)
        bullets.add(bullet)

class Boss(GameSprite):
    side = 'left'
    def update(self):
        if self.rect.x <= 100:
            self.side = 'right'
        if self.rect.x >= win_width - 150:
            self.side = 'left'
        if self.side == 'left':
            self.rect.x -= self.speed
        else:
            self.rect.x += self.speed

class Enemy(GameSprite):
    def update(self):
        self.rect.y += self.speed
        global lost
        if self.rect.y > win_height:
            self.rect.x = randint(80, win_width - 80)
            self.rect.y = 0
            lost += 1

class Bullet(GameSprite):
    def update(self):
        self.rect.y += self.speed
        if self.rect.y < 0:
            self.kill()

win_width = 700
win_height = 500
display.set_caption("Shoot the VIRUS")
window = display.set_mode((win_width, win_height))
background = transform.scale(image.load(img_back), (win_width, win_height))

ship = Player(img_hero, 5, win_height - 100, 150, 100, 10)

bat = Boss(img_realboss, 250, 50, 120, 90, 3)
bosss = sprite.Group()

monsters = sprite.Group()
for i in range(0, 1):
    monsters.add(Enemy(img_enemy, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))
    monsters.add(Enemy(img_boss, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))
    monsters.add(Enemy(img_enemy3, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))

    
    monsters.add(Enemy(img_enemy4, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))

bullets = sprite.Group()

finish = False
run = True

fire_delay = 100
last_shot = 0
shooting = False

while run:
    for e in event.get():
        if e.type == QUIT:
            run = False
        elif e.type == KEYDOWN:
            if e.key == K_SPACE:
                shooting = True
                fire_sound.play()
                ship.fire()
        elif e.type == KEYUP:
            if e.key == K_SPACE:
                shooting = False

    current_time = pygame.time.get_ticks()

    if shooting and current_time - last_shot > fire_delay:
        ship.fire()
        fire_sound.play()
        last_shot = current_time

    if not finish:
        window.blit(background, (0,0))

        text = font2.render("Score: " + str(score), True, (255, 255, 255))
        window.blit(text, (10,20))

        text_lose = font2.render("Missed: " + str(lost), True, (255, 255, 255))
        window.blit(text_lose, (10,50))

        ship.update()
        bullets.update()
        ship.reset()
        bullets.draw(window)

        # Jika boss belum muncul, virus tetap jalan
        if not boss_spawned:
            monsters.update()
            monsters.draw(window)

        # Peluru kena monster biasa
        if not boss_spawned:
            collides = sprite.groupcollide(monsters, bullets, True, True)
            for c in collides:
                score += 1
                monsters.add(Enemy(img_enemy, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))
                monsters.add(Enemy(img_boss, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))
                monsters.add(Enemy(img_enemy3, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))
                monsters.add(Enemy(img_enemy4, randint(80, win_width - 80), -40, 80, 50, randint(1, 2)))

        # Kalah jika tertabrak atau terlalu banyak miss
        if not boss_spawned and (sprite.spritecollide(ship, monsters, False) or lost >= max_lost):
            finish = True
            window.blit(lose, (200,200))

        # ------------------ BOSS MUNCUL ------------------
        if score >= goal and not boss_spawned:
            boss_spawned = True
            bosss.add(bat)

            # HAPUS SEMUA VIRUS
            for m in monsters:
                m.kill()
            monsters.empty()

        # ------------------ BOSS UPDATE ------------------
        if boss_spawned:
            bat.update()
            bosss.draw(window)

            # Tampilkan HP Boss
            boss_hp_text = font2.render("Boss HP: " + str(boss_hp), True, (255, 0, 0))
            window.blit(boss_hp_text, (500,20))

            # Peluru kena boss
            boss_hit = sprite.groupcollide(bosss, bullets, False, True)
            for hit in boss_hit:
                boss_hp -= 5
                if boss_hp <= 0:
                    finish = True
                    bosss.remove(bat)
                    window.blit(win, (200,200))

    display.update()
    time.delay(40)