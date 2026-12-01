
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="2D Geometric Transformations",
    page_icon="📐",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------
st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
h1, h2, h3 {
    color: #172554;
}
.stMetric {
    background-color: white;
    padding: 14px;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# PROJECT TITLE
# --------------------------------------------------
st.title("📐 2D Geometric Transformations")
st.subheader("In Computer Graphics Using Matrices")

st.markdown("""
Explore how mathematical matrices change the position, size,
orientation and shape of a 2D object.
""")

st.divider()

# --------------------------------------------------
# ORIGINAL TRIANGLE
# Each column represents one vertex.
# A = (1,1), B = (3,1), C = (2,3)
# Homogeneous coordinates: (x, y, 1)
# --------------------------------------------------
P = np.array([
    [1, 3, 2],
    [1, 1, 3],
    [1, 1, 1]
], dtype=float)

# --------------------------------------------------
# TRANSFORMATION MATRICES
# --------------------------------------------------
def translation(tx, ty):
    return np.array([
        [1, 0, tx],
        [0, 1, ty],
        [0, 0, 1]
    ], dtype=float)


def scaling(sx, sy):
    return np.array([
        [sx, 0, 0],
        [0, sy, 0],
        [0, 0, 1]
    ], dtype=float)


def rotation(angle):
    theta = np.radians(angle)
    c = np.cos(theta)
    s = np.sin(theta)

    return np.array([
        [c, -s, 0],
        [s,  c, 0],
        [0,  0, 1]
    ], dtype=float)


def reflection_x():
    return np.array([
        [1,  0, 0],
        [0, -1, 0],
        [0,  0, 1]
    ], dtype=float)


def reflection_y():
    return np.array([
        [-1, 0, 0],
        [ 0, 1, 0],
        [ 0, 0, 1]
    ], dtype=float)


def reflection_origin():
    return np.array([
        [-1,  0, 0],
        [ 0, -1, 0],
        [ 0,  0, 1]
    ], dtype=float)


def shear_x(k):
    return np.array([
        [1, k, 0],
        [0, 1, 0],
        [0, 0, 1]
    ], dtype=float)


def shear_y(k):
    return np.array([
        [1, 0, 0],
        [k, 1, 0],
        [0, 0, 1]
    ], dtype=float)


# --------------------------------------------------
# AREA CALCULATION
# --------------------------------------------------
def calculate_area(points):
    x = points[0, :]
    y = points[1, :]

    return abs(
        np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))
    ) / 2


# --------------------------------------------------
# SIDEBAR CONTROLS
# --------------------------------------------------
st.sidebar.title("Transformation Controls")

choice = st.sidebar.selectbox(
    "Choose a transformation",
    [
        "Translation",
        "Scaling",
        "Rotation",
        "Reflection X-axis",
        "Reflection Y-axis",
        "Reflection Origin",
        "Shear X",
        "Shear Y",
        "Composite Transformation",
        "Rotation About Centroid"
    ]
)

M = np.eye(3)
description = ""

# --------------------------------------------------
# INDIVIDUAL TRANSFORMATIONS
# --------------------------------------------------
if choice == "Translation":
    tx = st.sidebar.slider("Horizontal movement (tx)", -5.0, 5.0, 2.0, 0.5)
    ty = st.sidebar.slider("Vertical movement (ty)", -5.0, 5.0, 1.0, 0.5)

    M = translation(tx, ty)
    description = f"Moves the triangle by ({tx}, {ty})."


elif choice == "Scaling":
    sx = st.sidebar.slider("X scaling factor", 0.1, 3.0, 2.0, 0.1)
    sy = st.sidebar.slider("Y scaling factor", 0.1, 3.0, 2.0, 0.1)

    M = scaling(sx, sy)
    description = "Changes the size of the triangle."


elif choice == "Rotation":
    angle = st.sidebar.slider("Rotation angle (degrees)", 0, 360, 90, 5)

    M = rotation(angle)
    description = f"Rotates the triangle {angle}° anticlockwise around the origin."


elif choice == "Reflection X-axis":
    M = reflection_x()
    description = "Reflects the triangle across the X-axis."


elif choice == "Reflection Y-axis":
    M = reflection_y()
    description = "Reflects the triangle across the Y-axis."


elif choice == "Reflection Origin":
    M = reflection_origin()
    description = "Reflects the triangle through the origin."


elif choice == "Shear X":
    k = st.sidebar.slider("Horizontal shear factor (k)", -2.0, 2.0, 1.0, 0.1)

    M = shear_x(k)
    description = f"Horizontal shear with factor k = {k}."


elif choice == "Shear Y":
    k = st.sidebar.slider("Vertical shear factor (k)", -2.0, 2.0, 1.0, 0.1)

    M = shear_y(k)
    description = f"Vertical shear with factor k = {k}."


# --------------------------------------------------
# COMPOSITE TRANSFORMATIONS
# --------------------------------------------------
elif choice == "Composite Transformation":
    composite_type = st.sidebar.selectbox(
        "Choose the order",
        [
            "Rotate then Translate",
            "Translate then Rotate",
            "Rotate then Scale",
            "Scale then Rotate"
        ]
    )

    angle = st.sidebar.slider("Rotation angle", 0, 360, 90, 5)
    dx = st.sidebar.slider("Translation X", -5.0, 5.0, 4.0, 0.5)
    dy = st.sidebar.slider("Translation Y", -5.0, 5.0, 0.0, 0.5)
    factor = st.sidebar.slider("Scaling factor", 0.1, 3.0, 2.0, 0.1)

    R = rotation(angle)
    T = translation(dx, dy)
    S = scaling(factor, factor)

    if composite_type == "Rotate then Translate":
        M = T @ R
    elif composite_type == "Translate then Rotate":
        M = R @ T
    elif composite_type == "Rotate then Scale":
        M = S @ R
    else:
        M = R @ S

    description = (
        f"Composite transformation: {composite_type}. "
        "The rightmost matrix acts first."
    )


# --------------------------------------------------
# ROTATION ABOUT CENTROID
# --------------------------------------------------
elif choice == "Rotation About Centroid":
    angle = st.sidebar.slider("Rotation angle", 0, 360, 90, 5)

    centroid_x = np.mean(P[0, :])
    centroid_y = np.mean(P[1, :])

    M = (
        translation(centroid_x, centroid_y)
        @ rotation(angle)
        @ translation(-centroid_x, -centroid_y)
    )

    description = (
        f"Rotates around the centroid "
        f"({centroid_x:.2f}, {centroid_y:.2f})."
    )


# --------------------------------------------------
# APPLY TRANSFORMATION
# --------------------------------------------------
P_new = M @ P

determinant = np.linalg.det(M[:2, :2])
original_area = calculate_area(P)
new_area = calculate_area(P_new)

# --------------------------------------------------
# MAIN DISPLAY
# --------------------------------------------------
st.markdown("### Transformation Visualization")
st.info(description)

left, right = st.columns([1.5, 1])

with left:
    fig, ax = plt.subplots(figsize=(8, 6))

    # Original triangle
    
    original = np.vstack((P[:2, :].T, P[:2, 0]))
    ax.plot(
        original[:, 0],
        original[:, 1],
        "o--",
        label="Original Triangle",
        linewidth=2
    )

    # Transformed triangle
    
    transformed = np.vstack((P_new[:2, :].T, P_new[:2, 0]))
    ax.plot(
        transformed[:, 0],
        transformed[:, 1],
        "o-",
        label="Transformed Triangle",
        linewidth=2
    )

    # Vertex labels
    names = ["A", "B", "C"]

    for i, name in enumerate(names):
        ax.annotate(
            name,
            (P[0, i], P[1, i]),
            xytext=(5, 5),
            textcoords="offset points"
        )

        ax.annotate(
            name + "'",
            (P_new[0, i], P_new[1, i]),
            xytext=(5, 5),
            textcoords="offset points"
        )

    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.set_xlabel("X-axis")
    ax.set_ylabel("Y-axis")
    ax.set_title("Original vs Transformed Triangle")
    ax.legend()
    ax.set_aspect("equal", adjustable="datalim")

    st.pyplot(fig)
    plt.close(fig)


with right:
    st.markdown("### Mathematical Results")

    st.metric("Original Area", f"{original_area:.2f} square units")
    st.metric("Transformed Area", f"{new_area:.2f} square units")
    st.metric("Determinant", f"{determinant:.3f}")

    st.markdown("#### Transformation Matrix")
    st.code(np.array2string(M, precision=3, suppress_small=True))

    st.markdown("#### Transformed Coordinates")

    for i, name in enumerate(["A", "B", "C"]):
        st.write(
            f"**{name}'** = "
            f"({P_new[0, i]:.3f}, {P_new[1, i]:.3f})"
        )

# --------------------------------------------------
# PROJECT INFORMATION
# --------------------------------------------------
st.divider()

st.markdown("### About This Project")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Mathematical Concepts**")
    st.write("Matrix multiplication")
    st.write("Homogeneous coordinates")
    st.write("Linear transformations")

with col2:
    st.markdown("**Transformations**")
    st.write("Translation and scaling")
    st.write("Rotation and reflection")
    st.write("Shearing and composition")

with col3:
    st.markdown("**Technologies Used**")
    st.write("Python")
    st.write("NumPy")
    st.write("Matplotlib and Streamlit")

st.caption(
    "2D Geometric Transformations in Computer Graphics Using Matrices"
)
