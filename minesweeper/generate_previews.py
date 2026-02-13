import os
import pygame


def init_pygame():
    """
    Initialize pygame in headless mode so we can capture surfaces without
    opening a visible window.
    """
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()


def load_fonts():
    """
    Load the OpenSans font in three sizes to keep parity with the UI.
    """
    font_path = "assets/fonts/OpenSans-Regular.ttf"
    return (
        pygame.font.Font(font_path, 20),
        pygame.font.Font(font_path, 28),
        pygame.font.Font(font_path, 40),
    )


def draw_instructions(surface, smallFont, mediumFont, largeFont, width, height):
    surface.fill((0, 0, 0))

    title = largeFont.render("Play Minesweeper", True, (255, 255, 255))
    titleRect = title.get_rect()
    titleRect.center = ((width / 2), 50)
    surface.blit(title, titleRect)

    rules = [
        "Click a cell to reveal it.",
        "Right-click a cell to mark it as a mine.",
        "Mark all mines successfully to win!",
    ]
    for i, rule in enumerate(rules):
        line = smallFont.render(rule, True, (255, 255, 255))
        lineRect = line.get_rect()
        lineRect.center = ((width / 2), 150 + 30 * i)
        surface.blit(line, lineRect)

    buttonRect = pygame.Rect((width / 4), (3 / 4) * height, width / 2, 50)
    buttonText = mediumFont.render("Play Game", True, (0, 0, 0))
    buttonTextRect = buttonText.get_rect()
    buttonTextRect.center = buttonRect.center
    pygame.draw.rect(surface, (255, 255, 255), buttonRect)
    surface.blit(buttonText, buttonTextRect)


def draw_board(surface, smallFont, mediumFont, width, height):
    surface.fill((0, 0, 0))

    BOARD_PADDING = 20
    board_width = ((2 / 3) * width) - (BOARD_PADDING * 2)
    board_height = height - (BOARD_PADDING * 2)
    cell_size = int(min(board_width / 8, board_height / 8))
    board_origin = (BOARD_PADDING, BOARD_PADDING)

    flag_img = pygame.image.load("assets/images/flag.png")
    flag_img = pygame.transform.scale(flag_img, (cell_size, cell_size))
    mine_img = pygame.image.load("assets/images/mine.png")
    mine_img = pygame.transform.scale(mine_img, (cell_size, cell_size))

    mines = {(0, 3), (3, 5), (6, 1)}
    revealed = {
        (0, 0),
        (0, 1),
        (1, 1),
        (2, 2),
        (3, 2),
        (4, 4),
        (5, 4),
        (5, 5),
        (6, 6),
    }
    flags = {(0, 3), (3, 5)}

    def neighbors_count(cell):
        i, j = cell
        count = 0
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                if 0 <= ni < 8 and 0 <= nj < 8 and (ni, nj) in mines:
                    count += 1
        return count

    cells = []
    for i in range(8):
        row = []
        for j in range(8):
            rect = pygame.Rect(
                board_origin[0] + j * cell_size,
                board_origin[1] + i * cell_size,
                cell_size,
                cell_size,
            )
            pygame.draw.rect(surface, (180, 180, 180), rect)
            pygame.draw.rect(surface, (255, 255, 255), rect, 3)

            if (i, j) in mines and (i, j) not in revealed:
                pass
            if (i, j) in flags:
                surface.blit(flag_img, rect)
            elif (i, j) in revealed:
                count = neighbors_count((i, j))
                number = smallFont.render(str(count), True, (0, 0, 0))
                numberRect = number.get_rect()
                numberRect.center = rect.center
                surface.blit(number, numberRect)
            row.append(rect)
        cells.append(row)

    sidebar_x = (2 / 3) * width + BOARD_PADDING
    aiButton = pygame.Rect(sidebar_x, (1 / 3) * height - 50, (width / 3) - BOARD_PADDING * 2, 50)
    buttonText = mediumFont.render("AI Move", True, (0, 0, 0))
    buttonRect = buttonText.get_rect()
    buttonRect.center = aiButton.center
    pygame.draw.rect(surface, (255, 255, 255), aiButton)
    surface.blit(buttonText, buttonRect)

    resetButton = pygame.Rect(sidebar_x, (1 / 3) * height + 20, (width / 3) - BOARD_PADDING * 2, 50)
    buttonText = mediumFont.render("Reset", True, (0, 0, 0))
    buttonRect = buttonText.get_rect()
    buttonRect.center = resetButton.center
    pygame.draw.rect(surface, (255, 255, 255), resetButton)
    surface.blit(buttonText, buttonRect)

    statusText = mediumFont.render("In Progress", True, (255, 255, 255))
    statusRect = statusText.get_rect()
    statusRect.center = ((5 / 6) * width, (2 / 3) * height)
    surface.blit(statusText, statusRect)

    # Show an uncovered mine for drama
    mine_rect = pygame.Rect(
        board_origin[0] + 6 * cell_size,
        board_origin[1] + 1 * cell_size,
        cell_size,
        cell_size,
    )
    surface.blit(mine_img, mine_rect)


def main():
    init_pygame()
    smallFont, mediumFont, largeFont = load_fonts()

    width, height = 600, 400
    surface = pygame.Surface((width, height))

    draw_instructions(surface, smallFont, mediumFont, largeFont, width, height)
    pygame.image.save(surface, "assets/images/preview-instructions.png")

    draw_board(surface, smallFont, mediumFont, width, height)
    pygame.image.save(surface, "assets/images/preview-gameplay.png")

    pygame.quit()


if __name__ == "__main__":
    main()

