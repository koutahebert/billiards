#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdio.h>
#include "phylib.h"

// PART I

phylib_object *phylib_new_still_ball(unsigned char number, phylib_coord *pos) {
    phylib_object *newObj = malloc(sizeof(phylib_object));
    if (newObj == NULL) {
        return NULL;
    }

    newObj->type = 0;
    newObj->obj.still_ball.number = number;
    newObj->obj.still_ball.pos = *pos;

    return newObj;
}

phylib_object *phylib_new_rolling_ball(unsigned char number, phylib_coord *pos,
                                       phylib_coord *vel, phylib_coord *acc) {
    phylib_object *newObj = malloc(sizeof(phylib_object));
    if (newObj == NULL) {
        return NULL;
    }

    newObj->type = 1;
    newObj->obj.rolling_ball.number = number;
    newObj->obj.rolling_ball.pos = *pos;
    newObj->obj.rolling_ball.vel = *vel;
    newObj->obj.rolling_ball.acc = *acc;

    return newObj;
}

phylib_object *phylib_new_hole(phylib_coord *pos) {
    phylib_object *newObj = malloc(sizeof(phylib_object));
    if (newObj == NULL) {
        return NULL;
    }

    newObj->type = 2;
    newObj->obj.hole.pos = *pos;

    return newObj;
}

phylib_object *phylib_new_hcushion(double y) {
    phylib_object *newObj = malloc(sizeof(phylib_object));
    if (newObj == NULL) {
        return NULL;
    }

    newObj->type = 3;
    newObj->obj.hcushion.y = y;

    return newObj;
}

phylib_object *phylib_new_vcushion(double x) {
    phylib_object *newObj = malloc(sizeof(phylib_object));
    if (newObj == NULL) {
        return NULL;
    }

    newObj->type = 4;
    newObj->obj.vcushion.x = x;

    return newObj;
}

phylib_coord *new_coord(double x, double y) {
    phylib_coord *newCoord = malloc(sizeof(phylib_coord));
    if (newCoord == NULL) {
        return NULL;
    }

    newCoord->x = x;
    newCoord->y = y;

    return newCoord;
}

phylib_table *phylib_new_table(void) {
    phylib_table *table = malloc(sizeof(phylib_table));
    if (table == NULL) {
        return NULL;
    }

    table->time = 0.0;
    table->object[0] = phylib_new_hcushion(0.0);
    table->object[1] = phylib_new_hcushion(PHYLIB_TABLE_LENGTH);
    table->object[2] = phylib_new_vcushion(0.0);
    table->object[3] = phylib_new_vcushion(PHYLIB_TABLE_WIDTH);

    phylib_coord hole1 = {0.0, 0.0};
    table->object[4] = phylib_new_hole(&hole1);
    phylib_coord hole2 = {0.0, PHYLIB_TABLE_LENGTH / 2};
    table->object[5] = phylib_new_hole(&hole2);
    phylib_coord hole3 = {0.0, PHYLIB_TABLE_LENGTH};
    table->object[6] = phylib_new_hole(&hole3);
    
    phylib_coord hole4 = {PHYLIB_TABLE_WIDTH, 0.0};
    table->object[7] = phylib_new_hole(&hole4);
    phylib_coord hole5 = {PHYLIB_TABLE_WIDTH, PHYLIB_TABLE_LENGTH / 2};
    table->object[8] = phylib_new_hole(&hole5);
    phylib_coord hole6 = {PHYLIB_TABLE_WIDTH, PHYLIB_TABLE_LENGTH};
    table->object[9] = phylib_new_hole(&hole6);

    for (int i = 10; i < PHYLIB_MAX_OBJECTS; ++i) {
        table->object[i] = NULL;
    }

    return table;
}


// PART II

void phylib_copy_object(phylib_object **dest, phylib_object **src) {
    if ((*src) == NULL) {
        (*dest) = NULL;
        return;
    }

    phylib_object *new = malloc(sizeof(phylib_object));
    if (new == NULL) {  // if malloc fails
        return;
    }

    (*dest) = new;
    memcpy((*dest), (*src), sizeof(phylib_object));
}

phylib_table *phylib_copy_table(phylib_table *table) {
    phylib_table *newTable = malloc(sizeof(phylib_table));
    if (newTable == NULL) {
        return NULL;
    }

    newTable->time = table->time;

    // doing a deep copy
    for (int i = 0; i < PHYLIB_MAX_OBJECTS; ++i) {
        newTable->object[i] = NULL;
        if (table->object[i] != NULL) {
            phylib_copy_object(&(newTable->object[i]), &(table->object[i]));
        }
    }

    return newTable;
}

void phylib_add_object(phylib_table *table, phylib_object *object) {
    for (int i = 0; i < PHYLIB_MAX_OBJECTS; ++i) {
        if (table->object[i] == NULL) {
            table->object[i] = object;
            return;
        }
    }
}

void free_object(phylib_object *object) {
    switch (object->type) {
        case 0: // still ball
            free(&(object->obj.still_ball.pos));
            break;
        case 1: // rolling ball
            free(&(object->obj.rolling_ball.pos));
            free(&(object->obj.rolling_ball.vel));
            free(&(object->obj.rolling_ball.acc));
            break;
        case 2: // hole
            free(&(object->obj.hole.pos));
            break;
        default:
            break;
    }

    free(object);
}

void phylib_free_table(phylib_table *table) {
    for (int i = 0; i < PHYLIB_MAX_OBJECTS; ++i) {
        if (table->object[i] != NULL) {
            //free_object(table->object[i]);
            free(table->object[i]);
        }
    }

    free(table);
}

// c1 - c2
phylib_coord phylib_sub(phylib_coord c1, phylib_coord c2) {
    phylib_coord coord = {c1.x - c2.x, c1.y - c2.y};
    return coord;
}

double phylib_length(phylib_coord c) {
    return sqrt(c.x * c.x + c.y * c.y);
}

double phylib_dot_product(phylib_coord a, phylib_coord b) {
    return a.x * b.x + a.y * b.y;
}

double phylib_distance(phylib_object *obj1, phylib_object *obj2) {
    if (obj1->type != 1) {
        return -1.0;
    }

    switch (obj2->type) {
        case 0: // still ball
            return phylib_length(phylib_sub(obj1->obj.rolling_ball.pos, 
                                            obj2->obj.still_ball.pos))
                    - PHYLIB_BALL_DIAMETER;
        case 1: // rolling ball
            return phylib_length(phylib_sub(obj1->obj.rolling_ball.pos, 
                                            obj2->obj.rolling_ball.pos))
                    - PHYLIB_BALL_DIAMETER;
        case 2: // hole
            return phylib_length(phylib_sub(obj1->obj.rolling_ball.pos,
                                            obj2->obj.hole.pos))
                    - PHYLIB_HOLE_RADIUS;
        case 3: // hcushion
            return fabs(obj1->obj.rolling_ball.pos.y - obj2->obj.hcushion.y) 
                    - PHYLIB_BALL_RADIUS;
        case 4: // vcushion
            return fabs(obj1->obj.rolling_ball.pos.x - obj2->obj.vcushion.x) 
                    - PHYLIB_BALL_RADIUS;
    }
}


// PART III

void phylib_roll(phylib_object *new, phylib_object *old, double time) {
    if (old->type != 1 || new->type != 1) {
        return;
    }

    new->obj.rolling_ball.pos.x = old->obj.rolling_ball.pos.x
                                + (old->obj.rolling_ball.vel.x * time)
                                + (old->obj.rolling_ball.acc.x * time * time) / 2;
    new->obj.rolling_ball.pos.y = old->obj.rolling_ball.pos.y
                                + (old->obj.rolling_ball.vel.y * time)
                                + (old->obj.rolling_ball.acc.y * time * time) / 2;

    new->obj.rolling_ball.vel.x = old->obj.rolling_ball.vel.x 
                                + (old->obj.rolling_ball.acc.x * time);
    new->obj.rolling_ball.vel.y = old->obj.rolling_ball.vel.y 
                                + (old->obj.rolling_ball.acc.y * time);

    new->obj.rolling_ball.acc.x = old->obj.rolling_ball.acc.x;
    new->obj.rolling_ball.acc.y = old->obj.rolling_ball.acc.y;

    if (new->obj.rolling_ball.vel.x * old->obj.rolling_ball.vel.x < 0) {
        new->obj.rolling_ball.vel.x = 0;
        new->obj.rolling_ball.acc.x = 0;
    }
    if (new->obj.rolling_ball.vel.y * old->obj.rolling_ball.vel.y < 0) {
        new->obj.rolling_ball.vel.y = 0;
        new->obj.rolling_ball.acc.y = 0;
    }
}

unsigned char phylib_stopped(phylib_object *object) {
    if (phylib_length(object->obj.rolling_ball.vel) < PHYLIB_VEL_EPSILON) {
        phylib_coord pos = object->obj.rolling_ball.pos;
        unsigned char number = object->obj.rolling_ball.number;
        object->type = 0;
        object->obj.still_ball.number = number;
        object->obj.still_ball.pos = pos;
        return 1;
    }

    return 0;
}

void phylib_bounce(phylib_object **a, phylib_object **b) {
    switch ((*b)->type) {
        case 3: // hcushion
            (*a)->obj.rolling_ball.vel.y = -(*a)->obj.rolling_ball.vel.y;
            (*a)->obj.rolling_ball.acc.y = -(*a)->obj.rolling_ball.acc.y;
            break;
        case 4: // vcushion
            (*a)->obj.rolling_ball.vel.x = -(*a)->obj.rolling_ball.vel.x;
            (*a)->obj.rolling_ball.acc.x = -(*a)->obj.rolling_ball.acc.x;
            break;
        case 2: // hole
            free(*a);
            (*a) = NULL;
            break;
        case 0: { // still ball
            phylib_coord pos = (*b)->obj.still_ball.pos;
            phylib_coord acc = {0.0, 0.0};
            phylib_coord vel = {0.0, 0.0};
            unsigned char number = (*b)->obj.still_ball.number;

            // upgrade to rolling ball
            free((*b));
            (*b) = phylib_new_rolling_ball(number, &pos, &vel, &acc);
        } case 1: { // rolling ball
            phylib_coord r_ab = phylib_sub((*a)->obj.rolling_ball.pos, (*b)->obj.rolling_ball.pos);
            phylib_coord v_rel = phylib_sub((*a)->obj.rolling_ball.vel, (*b)->obj.rolling_ball.vel);
            double len = phylib_length(r_ab);
            phylib_coord n = {r_ab.x / len, r_ab.y / len};
            double v_rel_n = phylib_dot_product(v_rel, n);

            (*a)->obj.rolling_ball.vel.x -= v_rel_n * n.x;
            (*a)->obj.rolling_ball.vel.y -= v_rel_n * n.y;

            (*b)->obj.rolling_ball.vel.x += v_rel_n * n.x;
            (*b)->obj.rolling_ball.vel.y += v_rel_n * n.y;

            double speed_a = phylib_length((*a)->obj.rolling_ball.vel);
            if (speed_a > PHYLIB_VEL_EPSILON) {
                (*a)->obj.rolling_ball.acc.x = (-(*a)->obj.rolling_ball.vel.x) / speed_a * PHYLIB_DRAG;
                (*a)->obj.rolling_ball.acc.y = (-(*a)->obj.rolling_ball.vel.y) / speed_a * PHYLIB_DRAG;
            }
            double speed_b = phylib_length((*b)->obj.rolling_ball.vel);
            if (speed_b > PHYLIB_VEL_EPSILON) {
                (*b)->obj.rolling_ball.acc.x = (-(*b)->obj.rolling_ball.vel.x) / speed_b * PHYLIB_DRAG;
                (*b)->obj.rolling_ball.acc.y = (-(*b)->obj.rolling_ball.vel.y) / speed_b * PHYLIB_DRAG;
            }

            break;
        }
    }
}

unsigned char phylib_rolling(phylib_table *t) {
    unsigned char tally = 0;
    for (int i = 0; i < PHYLIB_MAX_OBJECTS; ++i) {
        if (t->object[i] != NULL && t->object[i]->type == 1) {
            ++tally;
        }
    }
    
    return tally;
}

phylib_table *phylib_segment(phylib_table *table) {
    if (phylib_rolling(table) == 0) {
        return NULL;
    }

    phylib_table *newTable = phylib_copy_table(table);
    int exit = 0; 

    for (double t = PHYLIB_SIM_RATE; t < PHYLIB_MAX_TIME; t += PHYLIB_SIM_RATE) {
        for (int i = 0; i < PHYLIB_MAX_OBJECTS; ++i) {
            if (table->object[i] != NULL && table->object[i]->type == 1) {
                // rolling all rolling balls
                phylib_roll(newTable->object[i], table->object[i], t);
                if (phylib_stopped(newTable->object[i]) == 1) {
                    exit = 1;
                    continue;
                }

                // check if distance between ball & any object is < 0
                for (int k = 0; k < PHYLIB_MAX_OBJECTS; ++k) {
                    if (k == i || newTable->object[i] == NULL || newTable->object[k] == NULL) {
                        // checking object[i] again in case ball fell in a hole
                        // & got freed
                        continue;
                    }
                    if (phylib_distance(newTable->object[i], newTable->object[k]) < 0) {
                        phylib_bounce(&(newTable->object[i]), &(newTable->object[k]));
                        exit = 1;
                    }
                }
            }
        }

        if (exit == 1 || t == PHYLIB_MAX_TIME) {
            newTable->time += t;
            break;
        }
    }

    return newTable;
}


// A2

char *phylib_object_string(phylib_object *object) {
    static char string[80];
    if (object == NULL) {
        snprintf(string, 80, "NULL;");
        return string;
    }

    switch (object->type) {
        case PHYLIB_STILL_BALL:
            snprintf(string, 80,
                "STILL_BALL (%d,%6.1lf,%6.1lf)",
                object->obj.still_ball.number,
                object->obj.still_ball.pos.x,
                object->obj.still_ball.pos.y);
            break;
        case PHYLIB_ROLLING_BALL:
            snprintf(string, 80,
                "ROLLING_BALL (%d,%6.1lf,%6.1lf,%6.1lf,%6.1lf,%6.1lf,%6.1lf)",
                object->obj.rolling_ball.number,
                object->obj.rolling_ball.pos.x,
                object->obj.rolling_ball.pos.y,
                object->obj.rolling_ball.vel.x,
                object->obj.rolling_ball.vel.y,
                object->obj.rolling_ball.acc.x,
                object->obj.rolling_ball.acc.y);
            break;
        case PHYLIB_HOLE:
            snprintf(string, 80,
                "HOLE (%6.1lf,%6.1lf)",
                object->obj.hole.pos.x,
                object->obj.hole.pos.y);
            break;
        case PHYLIB_HCUSHION:
            snprintf(string, 80,
                "HCUSHION (%6.1lf)",
                object->obj.hcushion.y);
            break;
        case PHYLIB_VCUSHION:
            snprintf(string, 80,
                "VCUSHION (%6.1lf)",
                object->obj.vcushion.x);
            break;
    }

    return string;
}
