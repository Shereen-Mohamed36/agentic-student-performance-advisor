
MATCH (n) DETACH DELETE n;

// ==========================================
// 1.(Courses)
// ==========================================
CREATE (c_math1:Course {name: "Math 1 (Calculus)", code: "MATH101"})
CREATE (c_math2:Course {name: "Math 2 (Linear Algebra and Differential Equations)", code: "MATH102"})
CREATE (c_phys:Course {name: "Physics", code: "PHYS101"})
CREATE (c_elec:Course {name: "Electronics", code: "ELEC102"})
CREATE (c_prog:Course {name: "Python Programming", code: "CS101"})
CREATE (c_ds:Course {name: "Data Structures", code: "CS201"})
CREATE (c_algo:Course {name: "Algorithms", code: "CS202"})
CREATE (c_is:Course {name: "Information Systems", code: "IS201"})
CREATE (c_or:Course {name: "Operations Research", code: "OR301"})
CREATE (c_stat:Course {name: "Probability and Statistics", code: "STAT101"})
CREATE (c_ds_intro:Course {name: "Introduction to Data Science", code: "DS101"})
CREATE (c_ai:Course {name: "Artificial Intelligence", code: "AI201"})
CREATE (c_ml:Course {name: "Machine Learning", code: "AI301"})

// ==========================================
// 2.(Topics)
// ==========================================
CREATE (t_calc:Topic {name: "Limits, Derivatives, and Integration"})
CREATE (t_linalg:Topic {name: "Matrices, Vector Spaces, and Eigenvalues"})
CREATE (t_mech:Topic {name: "Electricity, Magnetism, and Waves"})
CREATE (t_circuits:Topic {name: "Logic Gates, Diodes, and Transistors"})
CREATE (t_python:Topic {name: "Python Basics, OOP, and Pandas"})
CREATE (t_trees:Topic {name: "Trees, Graphs, Linked Lists, and Hash Tables"})
CREATE (t_dp:Topic {name: "Dynamic Programming, Sorting, and Graph Algorithms"})
CREATE (t_sdlc:Topic {name: "System Analysis, Design, and Database Modeling"})
CREATE (t_lp:Topic {name: "Linear Programming and Simplex Method"})
CREATE (t_prob:Topic {name: "Probability Distributions and Hypothesis Testing"})
CREATE (t_search:Topic {name: "Search Algorithms (A*, Minimax) and Knowledge Representation"})
CREATE (t_reg:Topic {name: "Supervised Regression and Classification Models"})

// ==========================================
// 3. (Resources)
// ==========================================
CREATE (r_3b1b_calc:Resource {title: "3Blue1Brown - Essence of Calculus", type: "YouTube Playlist", url: "https://www.youtube.com/playlist?list=PLZHQObOWTQDMsr9K-rj53DwVRMYO3t5Yr"})
CREATE (r_3b1b_la:Resource {title: "3Blue1Brown - Essence of Linear Algebra", type: "YouTube Playlist", url: "https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab"})
CREATE (r_khan_phys:Resource {title: "Khan Academy - Physics Library", type: "Interactive Course", url: "https://www.khanacademy.org/science/physics"})
CREATE (r_neso:Resource {title: "Neso Academy - Digital Electronics", type: "YouTube Playlist", url: "https://www.youtube.com/user/nesoacademy"})
CREATE (r_abdul:Resource {title: "Abdul Bari - Algorithms", type: "YouTube Playlist", url: "https://www.youtube.com/playlist?list=PLDN4rrl48XKpZkf03iYFl-O29szjTrs_O"})
CREATE (r_clrs:Resource {title: "Introduction to Algorithms (CLRS)", type: "Book", url: "https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/"})
CREATE (r_neetcode:Resource {title: "NeetCode - Data Structures & Algorithms", type: "Practice Platform", url: "https://neetcode.io/"})
CREATE (r_taha:Resource {title: "Operations Research: An Introduction by Hamdy Taha", type: "Book", url: "https://www.pearson.com"})
CREATE (r_statquest:Resource {title: "StatQuest with Josh Starmer", type: "YouTube Channel", url: "https://www.youtube.com/c/joshstarmer"})
CREATE (r_cs50_ai:Resource {title: "Harvard CS50's Introduction to AI with Python", type: "Online Course", url: "https://cs50.harvard.edu/ai/"})
CREATE (r_andrew_ml:Resource {title: "Andrew Ng - Machine Learning Specialization", type: "Online Course", url: "https://www.coursera.org/specializations/machine-learning-introduction"})
CREATE (r_lucid:Resource {title: "Lucidchart - System Analysis & UML Guides", type: "Documentation", url: "https://www.lucidchart.com/pages/uml"})

// ==========================================
// 4.  (Relationships)
// ==========================================

// - (Prerequisites) ---
CREATE (c_math2)-[:REQUIRES]->(c_math1)
CREATE (c_elec)-[:REQUIRES]->(c_phys)
CREATE (c_elec)-[:REQUIRES]->(c_math1)
CREATE (c_ds)-[:REQUIRES]->(c_prog)
CREATE (c_algo)-[:REQUIRES]->(c_ds)
CREATE (c_algo)-[:REQUIRES]->(c_math1)
CREATE (c_or)-[:REQUIRES]->(c_math2)
CREATE (c_or)-[:REQUIRES]->(c_stat)
CREATE (c_ai)-[:REQUIRES]->(c_ds)
CREATE (c_ai)-[:REQUIRES]->(c_algo)
CREATE (c_ai)-[:REQUIRES]->(c_stat)
CREATE (c_ml)-[:REQUIRES]->(c_ai)
CREATE (c_ml)-[:REQUIRES]->(c_math2)
CREATE (c_ml)-[:REQUIRES]->(c_stat)
CREATE (c_ds_intro)-[:REQUIRES]->(c_prog)
CREATE (c_ds_intro)-[:REQUIRES]->(c_stat)

// -(COVERS) ---
CREATE (c_math1)-[:COVERS]->(t_calc)
CREATE (c_math2)-[:COVERS]->(t_linalg)
CREATE (c_phys)-[:COVERS]->(t_mech)
CREATE (c_elec)-[:COVERS]->(t_circuits)
CREATE (c_prog)-[:COVERS]->(t_python)
CREATE (c_ds)-[:COVERS]->(t_trees)
CREATE (c_algo)-[:COVERS]->(t_dp)
CREATE (c_is)-[:COVERS]->(t_sdlc)
CREATE (c_or)-[:COVERS]->(t_lp)
CREATE (c_stat)-[:COVERS]->(t_prob)
CREATE (c_ai)-[:COVERS]->(t_search)
CREATE (c_ml)-[:COVERS]->(t_reg)

//  (RECOMMENDED_RESOURCE) 
CREATE (t_calc)-[:RECOMMENDED_RESOURCE]->(r_3b1b_calc)
CREATE (t_linalg)-[:RECOMMENDED_RESOURCE]->(r_3b1b_la)
CREATE (t_mech)-[:RECOMMENDED_RESOURCE]->(r_khan_phys)
CREATE (t_circuits)-[:RECOMMENDED_RESOURCE]->(r_neso)
CREATE (t_trees)-[:RECOMMENDED_RESOURCE]->(r_neetcode)
CREATE (c_algo)-[:RECOMMENDED_RESOURCE]->(r_abdul)
CREATE (t_dp)-[:RECOMMENDED_RESOURCE]->(r_clrs)
CREATE (c_or)-[:RECOMMENDED_RESOURCE]->(r_taha)
CREATE (t_prob)-[:RECOMMENDED_RESOURCE]->(r_statquest)
CREATE (c_ai)-[:RECOMMENDED_RESOURCE]->(r_cs50_ai)
CREATE (c_ml)-[:RECOMMENDED_RESOURCE]->(r_andrew_ml)
CREATE (t_reg)-[:RECOMMENDED_RESOURCE]->(r_statquest)
CREATE (t_sdlc)-[:RECOMMENDED_RESOURCE]->(r_lucid);
