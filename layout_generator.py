import random
import uuid
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# --- Constants ---
# --- Constants ---
DEFAULT_CONFIG = {
    'SITE_WIDTH': 200,
    'SITE_HEIGHT': 140,
    'BOUNDARY_OFFSET': 10,
    'BUILDING_SEPARATION': 15,
    'PLAZA_SIZE': 40,
    'PLAZA_X': 80, # (200 - 40) / 2
    'PLAZA_Y': 50, # (140 - 40) / 2
    'NEIGHBOR_MIX_DIST': 60
}

# --- Classes ---
class Building:
    def __init__(self, b_type, x, y):
        self.id = uuid.uuid4()
        self.type = b_type
        self.x = x
        self.y = y
        self.width = 30 if b_type == 'A' else 20
        self.height = 20

    @property
    def rect(self):
        """Returns (x, y, width, height)"""
        return (self.x, self.y, self.width, self.height)
    
    def get_expanded_rect(self, separation):
        """Returns rect expanded by half separation for easy collision check"""
        half_sep = separation / 2.0
        return (
            self.x - half_sep, 
            self.y - half_sep, 
            self.width + separation, 
            self.height + separation
        )

# --- Constraints ---
def is_overlapping(rect1, rect2):
    """Check if two rectangles (x, y, w, h) overlap"""
    r1_x, r1_y, r1_w, r1_h = rect1
    r2_x, r2_y, r2_w, r2_h = rect2
    
    return not (r1_x + r1_w <= r2_x or
                r2_x + r2_w <= r1_x or
                r1_y + r1_h <= r2_y or
                r2_y + r2_h <= r1_y)

def check_bounds(b, config):
    offset = config['BOUNDARY_OFFSET']
    width = config['SITE_WIDTH']
    height = config['SITE_HEIGHT']
    
    return (b.x >= offset and 
            b.y >= offset and 
            b.x + b.width <= width - offset and 
            b.y + b.height <= height - offset)

def check_plaza(b, config):
    # Dynamic plaza size/pos if needed, otherwise static from config
    # Use config values if dynamic plaza support is wanted, else use defaults or config
    # Assignment says Plaza is 40x40 in "middle".
    # We will assume config has updated PLAZA_X/Y/SIZE if changed.
    
    # Recalculate Plaza X/Y if site size changes? 
    # For now, trust config values.
    
    p_x = config.get('PLAZA_X', 80)
    p_y = config.get('PLAZA_Y', 50)
    p_size = config.get('PLAZA_SIZE', 40)
    
    plaza_rect = (p_x, p_y, p_size, p_size)
    return not is_overlapping(b.rect, plaza_rect)

def check_separation(new_b, existing_buildings, config):
    sep = config['BUILDING_SEPARATION']
    new_rect = new_b.get_expanded_rect(sep)
    
    for b in existing_buildings:
        if is_overlapping(new_rect, b.get_expanded_rect(sep)):
            return False
    return True

def get_closest_distance(b1, b2):
    r1 = b1.rect
    r2 = b2.rect
    
    left = max(0, r2[0] - (r1[0] + r1[2]), r1[0] - (r2[0] + r2[2]))
    top = max(0, r2[1] - (r1[1] + r1[3]), r1[1] - (r2[1] + r2[3]))
    
    return (left**2 + top**2)**0.5

def check_neighbor_mix(buildings, config):
    limit = config['NEIGHBOR_MIX_DIST']
    towers_a = [b for b in buildings if b.type == 'A']
    towers_b = [b for b in buildings if b.type == 'B']
    
    if not towers_a: return True
    if not towers_b: return False 
    
    all_good = True
    for a in towers_a:
        has_neighbor = False
        for b in towers_b:
            if get_closest_distance(a, b) <= limit:
                has_neighbor = True
                break
        if not has_neighbor:
            all_good = False
            break
            
    return all_good

# --- Generator ---
def generate_layout(config=DEFAULT_CONFIG):
    buildings = []
    
    # Extract config
    boundary_offset = config['BOUNDARY_OFFSET']
    site_w = config['SITE_WIDTH']
    site_h = config['SITE_HEIGHT']
    
    failures = 0
    max_consecutive_failures = 100
    
    while failures < max_consecutive_failures:
        # Pick type
        b_type = 'A' if random.random() > 0.6 else 'B' 
        
        # Random pos
        w = 30 if b_type == 'A' else 20
        h = 20
        
        # Valid range
        min_x = boundary_offset
        max_x = site_w - boundary_offset - w
        min_y = boundary_offset
        max_y = site_h - boundary_offset - h
        
        if max_x < min_x or max_y < min_y: 
            failures += 1
            continue
        
        x = random.uniform(min_x, max_x)
        y = random.uniform(min_y, max_y)
        
        new_b = Building(b_type, x, y)
        
        # Validations
        if (check_bounds(new_b, config) and 
            check_plaza(new_b, config) and 
            check_separation(new_b, buildings, config)):
            buildings.append(new_b)
            failures = 0
        else:
            failures += 1
            
    return buildings

# --- Visualization ---
def visualize(buildings, config=DEFAULT_CONFIG, filename="layout_result.png"):
    fig, ax = plt.subplots(figsize=(10, 7))
    
    w = config['SITE_WIDTH']
    h = config['SITE_HEIGHT']
    offset = config['BOUNDARY_OFFSET']
    p_x = config.get('PLAZA_X', 80)
    p_y = config.get('PLAZA_Y', 50)
    p_size = config.get('PLAZA_SIZE', 40)
    
    # Draw Site
    ax.add_patch(patches.Rectangle((0, 0), w, h, fill=False, edgecolor='black', linewidth=2))
    
    # Draw Boundary Offset Guide, if valid
    if w > 2*offset and h > 2*offset:
        ax.add_patch(patches.Rectangle((offset, offset), 
                                       w - 2*offset, 
                                       h - 2*offset, 
                                       fill=False, edgecolor='gray', linestyle='--'))
    
    # Draw Plaza
    ax.add_patch(patches.Rectangle((p_x, p_y), p_size, p_size, color='lightgray', label='Plaza (Empty)'))
    
    # Draw Buildings
    added_a_label = False
    added_b_label = False
    
    for b in buildings:
        color = 'blue' if b.type == 'A' else 'green'
        label = None
        if b.type == 'A' and not added_a_label:
            label = 'Type A'
            added_a_label = True
        elif b.type == 'B' and not added_b_label:
            label = 'Type B'
            added_b_label = True
            
        rect = patches.Rectangle((b.x, b.y), b.width, b.height, 
                                 facecolor=color, edgecolor='black', alpha=0.7, label=label)
        ax.add_patch(rect)
        
        # Add text label
        ax.text(b.x + b.width/2, b.y + b.height/2, b.type, 
                ha='center', va='center', color='white', fontsize=8, fontweight='bold')

    ax.set_xlim(-10, w + 10)
    ax.set_ylim(-10, h + 10)
    ax.set_aspect('equal')
    ax.legend(loc='upper right')
    ax.set_title(f"Layout Generator Result\nTotal Buildings: {len(buildings)}")
    
    if filename:
        plt.savefig(filename)
        print(f"Visualization saved to {filename}")
        
    return fig

# --- Main ---
if __name__ == "__main__":
    print("-" * 50)
    print("LAYOUT GENERATOR - REPORT")
    print("-" * 50)
    
    # Generate multiple layouts and save top 3
    num_to_save = 3
    
    for i in range(num_to_save):
        layout_name = f"Layout #{i+1}"
        print(f"\nGenerating {layout_name}...")
        
        layout = generate_layout()
        
        # Stats
        count_a = len([b for b in layout if b.type == 'A'])
        count_b = len([b for b in layout if b.type == 'B'])
        total_area = sum([b.width * b.height for b in layout])
        
        # Validation checks
        valid_mix = check_neighbor_mix(layout, DEFAULT_CONFIG)
        
        # Print Stats
        print(f"Stats for {layout_name}:")
        print(f"  - Total Buildings: {len(layout)}")
        print(f"  - Type A: {count_a}")
        print(f"  - Type B: {count_b}")
        print(f"  - Total Built Area: {total_area} m²")
        print(f"  - Rules Satisfied:")
        print(f"    - Boundary Offset: YES")
        print(f"    - Plaza Empty: YES")
        print(f"    - Separation (15m): YES")
        print(f"    - Neighbor Mix (<60m): {'YES' if valid_mix else 'NO (VIOLATION)'}")
        
        # Save Visualization
        fname = f"layout_result_{i+1}.png"
        visualize(layout, filename=fname)
    
    print("-" * 50)
    print(f"Done. Generated {num_to_save} layouts.")

