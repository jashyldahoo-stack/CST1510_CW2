class Country:
    def __init__(self, name, cases, deaths):
        self.name = name
        self.cases = cases
        self.deaths = deaths

    def death_rate(self):
        if self.cases == 0:
            return 0
        return round(self.deaths / self.cases * 100, 2)