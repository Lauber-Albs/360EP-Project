class Calculations():
    """This class holds all calculations needed for the EP360-BBR Lookup Project."""
    def __init__(self):
        """Initialize."""
        # Construction year range from low to high
        self.cy_range_low_high = [1900, 1962, 1973,
            1999, 2009, 2015] # Inclusive-exclusive
        # Energy classes in kilowatt/m2/year
        self.energy_classes_kwhm2y = {'A2020': 27, 'A2015': 30, 'A2010': 52.5,
            'B': 70, 'C': 110, 'D': 150, 'E': 190, 'F-G': 240}
        self.add_x_area = {'A2020': 0, 'A2015': 1000, 'A2010': 1650, 
            'B': 2200, 'C': 3200, 'D': 4200, 'E': 5200, 'F-G': 6500}
        self.power_price = 2.3
        self.SCOP = 5.25
    
    def find_energy_label_of_building(self, last_construction_year):
        """
            Find the corresponding energy label for a building
            out from it's last construction year.

            PARAMETERS:
            :last_construction_year: - The last construction year;
                either the original construction year of the house or the last reconstruction year.
        """
        if last_construction_year >= self.cy_range_low_high[0] and last_construction_year < self.cy_range_low_high[1]:
            # Energy label D-G
            return 'D-G'
        elif last_construction_year >= self.cy_range_low_high[1] and last_construction_year < self.cy_range_low_high[2]:
            # Energy label D-F
            return 'D-F'
        elif last_construction_year >= self.cy_range_low_high[2] and last_construction_year < self.cy_range_low_high[3]:
            # Energy label C-E
            return 'C-E'
        elif last_construction_year >= self.cy_range_low_high[3] and last_construction_year < self.cy_range_low_high[4]:
            # Energy label B-C
            return 'B-C'
        else:
            # Energy label A-B
            return 'A-B'


    def calculate_expenses(self, registered_area, last_construction_year):
        """
            Calculate the minimum and maximum expenses per kilowatthour per year. (kWh/y)
            PARAMETERS:
            :registered_area: - The registered area of the lot.
            :last_construction_year: - The last construction year;
                either the original construction year of the house or the last reconstruction year.
            
            :return: [min_expense, max_expense]
        """
        # Calculating expenses out from the energy class(es) is done using this formula:
        # <kWh/m2/year> * <registered_area> + <x/area>
        # where <kWh/m2/year> is based also on the last construction year,
        # which will tell if it's an A2020, A2015 or A2010 energy class.
        if last_construction_year >= self.cy_range_low_high[4] and last_construction_year < self.cy_range_low_high[5]:
            # Smallest possible expenses: A2010
            # Biggest possible expenses: B
            min_expense = self.energy_classes_kwhm2y['A2010'] \
                * registered_area + self.add_x_area['A2010'] / registered_area
            max_expense = self.energy_classes_kwhm2y['B'] \
                * registered_area + self.add_x_area['B'] / registered_area
        elif last_construction_year >= self.cy_range_low_high[3] and last_construction_year < self.cy_range_low_high[4]:
            # Smallest possible expenses: B
            # Biggest possible expenses: C
            min_expense = self.energy_classes_kwhm2y['B'] \
                * registered_area + self.add_x_area['B'] / registered_area
            max_expense = self.energy_classes_kwhm2y['C'] \
                * registered_area + self.add_x_area['C'] / registered_area
        elif last_construction_year >= self.cy_range_low_high[2] and last_construction_year < self.cy_range_low_high[3]:
            # Smallest possible expenses: C
            # Biggest possible expenses: E
            min_expense = self.energy_classes_kwhm2y['C'] \
                * registered_area + self.add_x_area['C'] / registered_area
            max_expense = self.energy_classes_kwhm2y['E'] \
                * registered_area + self.add_x_area['E'] / registered_area
        elif last_construction_year >= self.cy_range_low_high[0] and last_construction_year < self.cy_range_low_high[2]:
            # Smallest possible expenses: D
            # Biggest possible expenses: F-G
            min_expense = self.energy_classes_kwhm2y['D'] \
                * registered_area + self.add_x_area['D'] / registered_area
            max_expense = self.energy_classes_kwhm2y['F-G'] \
                * registered_area + self.add_x_area['F-G'] / registered_area
        
        return [min_expense, max_expense]


    def calculate_heat_expense(self, registered_area):
        """
            Calculate the estimated expense for heat consumtion. (Monthly)
            PARAMETERS:
            :registered_area: - The registered area of the lot.

            :return: reachable_heat_expense
        """
        # VP dim calculations
        gaf = 52.5 * registered_area + self.add_x_area['A2010'] / registered_area
        energy_el = gaf / (self.SCOP * 0.9)
        power_expense_yearly = energy_el * self.power_price

        # Calculate reachable consumption.
        expense_lv_vp = power_expense_yearly
        reachable_heat_expense = expense_lv_vp / 12 # Monthly

        return reachable_heat_expense
