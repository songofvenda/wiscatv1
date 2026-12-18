# 1. The idea

## The problem

Drop a cat upside down from rest and it lands on its feet. Nothing pushes on it during the fall, and it starts with no spin, so its total angular momentum stays zero the whole way down. It still turns 180°.

It does this by changing its shape. A robot that can do the same could recover from a fall or a throw without wings, a tail or thrusters.

## The move: bend, then sweep

![Four steps of the move](images/bend-then-sweep.png)

Think of the body as two halves joined by a flexible spine.

1. **Bend.** The spine bends so the two halves make an angle.
2. **Sweep.** The direction of the bend travels once around the body. The amount of bend stays the same.
3. **Straighten.** The spine goes straight again.

During the sweep each half spins about its own long axis. Because the two halves are bent toward each other, these spins do not cancel along the body axis. The whole body ends up rolled, and at no moment did it have any net angular momentum.

This is the two-cylinder model of Kane and Scher (1969).

## How many degrees of freedom are needed

Two.

| Shape freedom | What happens |
|---|---|
| 0 (rigid body) | Cannot turn at all without an outside push |
| 1 (bend in one plane) | Bending and unbending retrace the same path. The turn made on the way out is undone on the way back. Net turn is zero |
| 2 (bend in two planes) | The bend direction can go around a loop, and one loop gives a net roll |

So the robot needs to bend up-down and left-right, independently. That is two actuated degrees of freedom.

The spine has 12 joints, but they are passive. Four cables in two opposing pairs set the overall bend, and each pair is driven by one motor. Twelve joints, two motors.

## Where this could be useful

Legged robots that fall, robots that are thrown or dropped into a site, and turning in space without fuel. These are possible uses. None of them was tested here.
