
    # Place tent
    def place_tent(self, r, c):

        if self.is_valid_move(r, c):

            self.tents.add((r, c))

            return True

        return False

    # Remove tent
    def remove_tent(self, r, c):

        position = (r, c)

        if position in self.tents:

            self.tents.remove(position)

            return True

        return False

    # Toggle tent
    def toggle_tent(self, r, c):

        position = (r, c)

        if position in self.tents:

            return self.remove_tent(r, c)

        return self.place_tent(r, c)

    # Mark grass
    def mark_grass(self, r, c):

        position = (r, c)

        if not self.is_inside(r, c):
            return False

        if position in self.trees:
            return False

        if position in self.tents:

            self.tents.remove(position)

        if position in self.grass:

            self.grass.remove(position)

        else:

            self.grass.add(position)

        return True

    # Count tents in each row
    def get_row_counts(self):

        counts = [0] * self.grid_size

        for r, c in self.tents:

            counts[r] += 1

        return counts

    # Count tents in each column
    def get_col_counts(self):

        counts = [0] * self.grid_size

        for r, c in self.tents:

            counts[c] += 1

        return counts

