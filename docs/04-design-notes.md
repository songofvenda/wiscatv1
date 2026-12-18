# 4. Design notes

The design changed several times in one week. These are the main turns.

## 1. Two boxes and a tail

The first model was two box-shaped halves with a tail. As first drawn it barely turned: the waist could not bend far enough and the body was too wide.

Lesson: the body should be long and narrow, and the waist must bend a lot.

Two part files from a later version of this box body are in [hardware/](../hardware/).

## 2. A soft helicoid spine

Next the waist became a soft, one-piece printed lattice spine pulled by four cables.

We moved away from it because a soft lattice shortens when the cables pull. That wastes cable travel and makes the bend hard to predict.

## 3. The rolling-disk spine

The final choice is a stack of rigid disks that roll on each other.

- It does not shorten under cable tension.
- It resists twisting, so the two halves cannot wind up against each other.
- It prints in ordinary rigid plastic.

## 4. Build the base first

Instead of building the whole robot, we built one torso standing on a foot plate as a test base, with the spine on top. That let us test the cables and motors on a table before thinking about a fall.
