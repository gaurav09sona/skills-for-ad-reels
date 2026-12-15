---
name: games
description: How to build a canvas game in apps/host with the shared utils (GameEngine, UtilsTouch, Animation, UtilsCanvas) and stop it when the app closes. Use whenever creating or editing a game.
---

# Games

A game is a desktop app, so follow the `desktop-app` skill too. Register it in the second array of `Desktop.apps.tsx`, the games page. Example to copy: `desktop/apps/skyAce/`.

## Structure

```
skyAce/
├── SkyAce.tsx          component: board, score, menu, buttons
├── SkyAce.styles.tsx
└── game/
    ├── Game.tsx        class: loop, input, rules
    ├── Game.types.tsx
    └── Sprites.tsx     drawing functions
```

- The game logic is a plain class, not React state
- Score, menus and buttons are React, with translations and theme values. The game reports changes with a callback

## Shared utils

| Need                                         | Use                                           |
| :------------------------------------------- | :-------------------------------------------- |
| Canvas and loop                              | `GameEngine`                                  |
| Touch and mouse                              | `UtilsTouch.listenToTouches`                  |
| Timed effects and fixed routes (roll, blast) | `Animation`                                   |
| Free movement (planes, bullets)              | Speed multiplied by the time since last frame |
| Rounded shapes                               | `UtilsCanvas.rectRound`                       |
| Images                                       | `UtilsImage.getImage`                         |
| Random values                                | `getRandomNumber`                             |
| Path finding                                 | `UtilsPath`                                   |

More in the `utils-catalog` skill.

## Game class

```tsx
import { GameEngine } from "@src/utils/GameEngine";
import { UtilsTouch } from "@src/utils/Touch";

type Props = {
	board: HTMLDivElement;
};

export class Game {
	private engine: GameEngine;
	private stopTouches = () => {};

	constructor({ board }: Props) {
		this.engine = new GameEngine({
			div: board,
			width: board.clientWidth,
			height: board.clientHeight,
			onStart: ({ ctx }) => this.initTouches(ctx.canvas),
			onUpdate: ({ ctx, timeDif }) => {
				this.update(Math.min(timeDif, 50));
				this.draw(ctx);
			},
		});
	}

	public start() {
		this.engine.start();
	}

	public stop() {
		this.engine.stop();
		this.stopTouches();
	}

	private initTouches(canvas: HTMLCanvasElement) {
		this.stopTouches = UtilsTouch.listenToTouches({
			div: canvas,
			onTouchEnd: (_e, _sx, _sy, _x, _y) => {},
		});
	}

	private update(_timeDif: number) {}

	private draw(_ctx: CanvasRenderingContext2D) {}
}
```

- `timeDif` is in milliseconds. Limit it, because it's very large after the browser tab was hidden
- `GameEngine` sets the canvas size once, multiplied by `devicePixelRatio`, and doesn't scale the context. Scale in `draw`, and handle resizing in the game if it needs it
- `onTouchMove` is called also when nothing is pressed. Keep track of the press yourself
- Initialize fields instead of using `!` when there is a sensible empty value

## Always stop the game

Stop the loop and remove every listener when the app closes. Otherwise the game keeps running in the background.

```tsx
useEffect(() => {
	let game: Game | null = null;

	if (refBoard.current) {
		game = new Game({ board: refBoard.current });
		game.start();
	}

	return () => {
		game?.stop();
	};
}, []);
```

Also remove keyboard listeners and disconnect observers in `stop`.

## Names and artwork

For a game inspired by an existing one, use an original name and original artwork.

## Check

- Play with mouse, with touch at phone size, and with the keyboard if supported
- Lose, restart, close and open the game again
- After closing, the loop and the `document` listeners are gone
