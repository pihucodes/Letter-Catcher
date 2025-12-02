import random
import pygame
import time
pygame.font.init()

WIDTH, HEIGHT = 700, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Letter Catcher")

BG = pygame.transform.scale(pygame.image.load("bg8.jpg"), (WIDTH, HEIGHT))

PLAYER_HEIGHT = 55
PLAYER_WIDTH = 50
PLAYER_VEL = 5
LETTER_VEL = 3
FONT = pygame.font.SysFont("comicsans", 28)
LARGE_FONT = pygame.font.SysFont("comicsans", 32, bold=True)  # Set bold=True for "You lost!" message


# Word list and image mapping
WORDS = [ "tree", "ball", "egg", "hat", "bed", "man", "milk", "cow", "mat", "jar", "eye", "owl", "fox", "fan", "car", "bus", "key", "bag"]
WORD_IMAGES = {word: f"{word}.png" for word in WORDS}

def load_image(word):
    """Load the image for the completed word if it exists."""
    try:
        image_path = WORD_IMAGES.get(word.lower())
        if image_path:
            return pygame.transform.scale(pygame.image.load(image_path), (WIDTH // 2, HEIGHT // 2))
    except FileNotFoundError:
        print(f"Image for {word} not found.")
    return None  # Return None if image not found or loading failed

def is_overlapping(new_pos, existing_letters):
    """Check if new letter position overlaps with any existing letters."""
    new_x, new_y = new_pos
    for _, pos in existing_letters:
        existing_x, existing_y = pos
        if abs(new_x - existing_x) < FONT.size("A")[0] and abs(new_y - existing_y) < FONT.size("A")[1]:
            return True
    return False

def draw(player, elapsed_time, letters, target_word, collected_letters, lost, display_image=None, words_completed=0):
    WIN.blit(BG, (0, 0))

    # Display time
    time_text = FONT.render(f"Time: {round(elapsed_time)}sec", 1, "white")
    WIN.blit(time_text, (10, 10))

    # Display target word
    word_text = FONT.render(f"Word: {target_word}", 1, "black")
    WIN.blit(word_text, (WIDTH - word_text.get_width() - 10, 10))

    # Display collected letters
    collected_text = FONT.render(f"Collected: {''.join(collected_letters)}", 1, "blue")
    WIN.blit(collected_text, (10, 50))

    pygame.draw.rect(WIN, "brown", player)

    # Draw falling letters
    for letter, pos in letters:
        letter_text = FONT.render(letter, 1, "black")
        WIN.blit(letter_text, pos)

    # Show image of completed word
    if display_image:
        WIN.blit(display_image, ((WIDTH - display_image.get_width()) // 2, HEIGHT // 3))

    # If player lost, show "You lost!" message and words completed
    if lost:
        lost_text = LARGE_FONT.render("YOU LOST!", 1, "RED")
        WIN.blit(lost_text, ((WIDTH - lost_text.get_width()) // 2, HEIGHT // 2))

        completed_text = FONT.render(f"Words completed: {words_completed}", 1, "blue")
        WIN.blit(completed_text, ((WIDTH - completed_text.get_width()) // 2, HEIGHT // 2 + 50))

    pygame.display.update()

def main():
    run = True
    player = pygame.Rect(200, HEIGHT - PLAYER_HEIGHT, PLAYER_WIDTH, PLAYER_HEIGHT)
    clock = pygame.time.Clock()
    start_time = time.time()
    elapsed_time = 0

    letter_add_increment = 1500
    letter_count = 0

    letters = []
    completed_words = set()  # Set to keep track of completed words
    target_word = random.choice([word for word in WORDS if word not in completed_words]).upper()
    collected_letters = []
    next_letter_index = 0
    lost = False
    display_image = None
    words_completed = 0
    image_display_start = None  # Tracks the start time of image display

    while run:
        letter_count += clock.tick(60)
        elapsed_time = time.time() - start_time

        # If an image is displayed, check if 8 seconds have passed and then hide the image
        if display_image:
            if (time.time() - image_display_start) >= 5:
                display_image = None
                image_display_start = None  # Reset the timer for future images
            draw(player, elapsed_time, letters, target_word, collected_letters, lost, display_image, words_completed)
            continue  # Skip the game updates to pause

        if letter_count > letter_add_increment:
            target_letter = target_word[next_letter_index]
            letter_x, letter_y = random.randint(0, WIDTH - FONT.size("A")[0]), -FONT.size("A")[1]

            while is_overlapping((letter_x, letter_y), letters):
                letter_x, letter_y = random.randint(0, WIDTH - FONT.size("A")[0]), -FONT.size("A")[1]

            letters.append((target_letter, [letter_x, letter_y]))

            for _ in range(2):
                random_letter = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                letter_x, letter_y = random.randint(0, WIDTH - FONT.size("A")[0]), -FONT.size("A")[1]

                while is_overlapping((letter_x, letter_y), letters):
                    letter_x, letter_y = random.randint(0, WIDTH - FONT.size("A")[0]), -FONT.size("A")[1]

                letters.append((random_letter, [letter_x, letter_y]))

            letter_add_increment = max(1000, letter_add_increment - 10)
            letter_count = 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player.x - PLAYER_VEL >= 0:
            player.x -= PLAYER_VEL
        if keys[pygame.K_RIGHT] and player.x + PLAYER_VEL + player.width <= WIDTH:
            player.x += PLAYER_VEL

        for letter, pos in letters[:]:
            pos[1] += LETTER_VEL
            if pos[1] > HEIGHT:
                letters.remove((letter, pos))
            elif pos[1] + FONT.size(letter)[1] >= player.y and player.collidepoint(pos[0], pos[1]):
                if letter == target_word[next_letter_index]:
                    collected_letters.append(letter)
                    next_letter_index += 1
                    if next_letter_index == len(target_word):
                        display_image = load_image(target_word)
                        image_display_start = time.time()  # Start the 8-second timer
                        print(f"You completed the word: {target_word}!")
                        words_completed += 1
                        completed_words.add(target_word.lower())

                        if len(completed_words) == len(WORDS):
                            print("Congratulations, you've completed all words!")
                            run = False  # End game as all words are completed
                            break

                        target_word = random.choice([word for word in WORDS if word not in completed_words]).upper()
                        collected_letters = []
                        next_letter_index = 0
                    letters.remove((letter, pos))
                else:
                    lost = True
                    run = False
                    break

        draw(player, elapsed_time, letters, target_word, collected_letters, lost, display_image, words_completed)

    if lost:
        draw(player, elapsed_time, letters, target_word, collected_letters, lost, words_completed=words_completed)
        pygame.time.delay(2000)

    pygame.quit()

if __name__ == "__main__":
    main()