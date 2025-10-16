from plyfile import PlyData, PlyElement
import numpy as np

def remove_black_gaussians(input_ply_path, output_ply_path, color_threshold=0.1):
    """
    Removes Gaussians with black or near-black colors from a .ply file.

    Args:
        input_ply_path (str): Path to the input .ply file.
        output_ply_path (str): Path to save the filtered .ply file.
        color_threshold (float): Maximum value for R, G, and B components
                                 to be considered "black".
    """
    plydata = PlyData.read(input_ply_path)
    elements = plydata.elements

    # Assuming the main element containing Gaussians is named 'vertex'
    if 'vertex' in [el.name for el in elements]:
        vertices = elements[0].data # Access the data of the first element

        # Extract color components (assuming f_dc_0, f_dc_1, f_dc_2 for base color)
        # These are often in a range like [0, 1] or related to spherical harmonics.
        # We'll treat them as RGB for simplicity, assuming they are normalized.
        # If they are not normalized, you might need to adjust the threshold.
        C0 = 0.28209479177387814
        colors = np.stack([vertices['f_dc_0'], vertices['f_dc_1'], vertices['f_dc_2']], axis=1)
        # Convert to [0, 1] range using base SH coefficient (clamped)
        colors01 = np.clip(0.5 + C0 * colors, 0.0, 1.0)

        # Identify non-black Gaussians based on threshold in [0, 1]
        is_not_black = np.any(colors01 > color_threshold, axis=1)

        # Filter the vertices
        filtered_vertices = vertices[is_not_black]

        # Create a new PlyElement with the filtered data
        new_vertex_element = PlyElement.describe(filtered_vertices, 'vertex')

        # Create a new PlyData object and write to file
        new_plydata = PlyData([new_vertex_element], text=plydata.text)
        new_plydata.write(output_ply_path)
        print(f"Removed black Gaussians. Saved to {output_ply_path}")
    else:
        print("No 'vertex' element found in the .ply file. Please check the file structure.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_ply_path", type=str, default="point_cloud.ply")
    parser.add_argument("--output_ply_path", type=str, default="point_cloud_filtered.ply")

    args = parser.parse_args()
    input_ply_path = args.input_ply_path
    output_ply_path = args.output_ply_path

    remove_black_gaussians(input_ply_path, output_ply_path)