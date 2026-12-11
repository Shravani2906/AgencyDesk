
import { useEffect, useState } from "react";
import api from "./api";
import "./App.css";

function App() {
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    agency_name: "",
  });
  const [clientName, setClientName] = useState("");
  const [clients, setClients] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [user, setUser] = useState(null);
  const [agencyId, setAgencyId] = useState(null);
  const [projects, setProjects] = useState([]);
  const [dashboardLoading, setDashboardLoading] = useState(false);
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");
  const [selectedClientId, setSelectedClientId] = useState("");
  const [creatingClient, setCreatingClient] = useState(false);
  const [creatingProject, setCreatingProject] = useState(false);
  const [taskTitle, setTaskTitle] = useState("");
  const [taskDescription, setTaskDescription] = useState("");
  const [taskPriority, setTaskPriority] = useState("medium");
  const [taskDueDate, setTaskDueDate] = useState("");
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [taskClientVisible, setTaskClientVisible] = useState(false);
  const [creatingTask, setCreatingTask] = useState(false);
  const [tasks, setTasks] = useState([]);
  const [projectStats, setProjectStats] = useState(null);
  const [timeHours, setTimeHours] = useState("");
  const [timeDescription, setTimeDescription] = useState("");
  const [selectedTaskId, setSelectedTaskId] = useState("");
  const [creatingTimeEntry, setCreatingTimeEntry] = useState(false);
  const [timeEntries, setTimeEntries] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadingFile, setUploadingFile] = useState(false);
  const [taskFiles, setTaskFiles] = useState([]);
  const [isClientUser, setIsClientUser] = useState(false);
  const [portalProjects, setPortalProjects] = useState([]);
  const [portalTasks, setPortalTasks] = useState({});
  const [selectedPortalProject, setSelectedPortalProject] = useState(null);
  const [portalComments, setPortalComments] = useState({});
const [commentInputs, setCommentInputs] = useState({});
  const [portalFiles, setPortalFiles] = useState({});
const [fileReviewInputs, setFileReviewInputs] = useState({});

  const loadDashboard = async () => {
  try {
    setDashboardLoading(true);

    const [userResponse, agencyResponse] = await Promise.all([
      api.get("/auth/me"),
      api.get("/auth/my-agencies"),
    ]);

    setUser(userResponse.data);

    const agency = agencyResponse.data[0];

    // Agency user
    if (agency) {
      setIsClientUser(false);
      setAgencyId(agency.agency_id);

      const [clientResponse, projectResponse] = await Promise.all([
        api.get(`/agencies/${agency.agency_id}/clients`),
        api.get(`/agencies/${agency.agency_id}/projects`),
      ]);

      setClients(clientResponse.data);
      setProjects(projectResponse.data);
      return;
    }

    // Client portal user
    const portalResponse = await api.get("/portal/projects");

    setIsClientUser(true);
    setPortalProjects(portalResponse.data);
    setAgencyId(null);

  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Unable to load dashboard."
    );
  } finally {
    setDashboardLoading(false);
  }
};

  useEffect(() => {
    if (localStorage.getItem("token")) {
      loadDashboard();
    }
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    setLoading(true);

    try {
      if (isRegister) {
        await api.post("/auth/register", form);
        setMessage("Registration successful! Please log in.");
        setIsRegister(false);
      } else {
        const response = await api.post("/auth/login", {
          email: form.email,
          password: form.password,
        });

        localStorage.setItem("token", response.data.access_token);
        await loadDashboard();
      }
    } catch (error) {
      setMessage(
        error.response?.data?.detail || "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    setUser(null);
    setAgencyId(null);
    setProjects([]);
    setForm({
      username: "",
      email: "",
      password: "",
      agency_name: "",
    });
  };

  const createClient = async (e) => {
  e.preventDefault();

  if (creatingClient) return;

  setCreatingClient(true);

  try {
    await api.post(`/agencies/${agencyId}/clients`, {
      name: clientName,
    });

    setClientName("");
    setMessage("Client created successfully!");

    const response = await api.get(`/agencies/${agencyId}/clients`);
    setClients(response.data);

  } catch (error) {
    setMessage(error.response?.data?.detail || "Could not create client.");
  } finally {
    setCreatingClient(false);
  }
};

  const loadClients = async () => {
    try {
      const response = await api.get(`/agencies/${agencyId}/clients`);
      setClients(response.data);
    } catch (error) {
      setMessage("Could not load clients.");
    }
  };

  const createProject = async (e) => {
  e.preventDefault();

  if (creatingProject) return;

  setCreatingProject(true);

  try {
    await api.post(`/agencies/${agencyId}/projects`, {
      client_id: Number(selectedClientId),
      name: projectName,
      description: projectDescription,
    });

    setProjectName("");
    setProjectDescription("");
    setSelectedClientId("");
    setMessage("Project created successfully!");

    const response = await api.get(
      `/agencies/${agencyId}/projects`
    );
    setProjects(response.data);

  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Could not create project."
    );
  } finally {
    setCreatingProject(false);
  }
};

const createTask = async (e) => {
  e.preventDefault();

  if (creatingTask) return;

  setCreatingTask(true);

  try {
    await api.post(`/projects/${selectedProjectId}/tasks`, {
      title: taskTitle,
      description: taskDescription,
      priority: taskPriority,
      due_date: taskDueDate || null,
      is_client_visible: taskClientVisible,
    });

    setTaskTitle("");
    setTaskDescription("");
    setTaskPriority("medium");
    setTaskDueDate("");
    setTaskClientVisible(false);

    setMessage("Task created successfully!");

    const response = await api.get(
      `/projects/${selectedProjectId}/tasks`
    );
    setTasks(response.data);

  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Could not create task."
    );
  } finally {
    setCreatingTask(false);
  }
};

  const loadTasks = async (projectId) => {
  if (!projectId) {
    setTasks([]);
    return;
  }

  try {
    const response = await api.get(`/projects/${projectId}/tasks`);
    setTasks(response.data);
  } catch (error) {
    setMessage("Could not load tasks.");
  }
};

  const updateTaskStatus = async (taskId, newStatus) => {
  try {
    await api.patch(`/tasks/${taskId}`, {
      status: newStatus,
    });

    setMessage("Task status updated successfully!");
    await loadTasks(selectedProjectId);
    await loadProjectStats(selectedProjectId);

  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Could not update task status."
    );
  }
};

  const loadProjectStats = async (projectId) => {
  if (!projectId) {
    setProjectStats(null);
    return;
  }

  try {
    const response = await api.get(
      `/projects/${projectId}/dashboard`
    );

    setProjectStats(response.data);
  } catch (error) {
    setMessage("Could not load project statistics.");
  }
};

  const createTimeEntry = async (e) => {
  e.preventDefault();

  if (creatingTimeEntry) return;

  setCreatingTimeEntry(true);

  try {
    await api.post(`/tasks/${selectedTaskId}/time-entries`, {
      hours: Number(timeHours),
      description: timeDescription,
    });

    setTimeHours("");
    setTimeDescription("");
    setMessage("Time entry added successfully!");

    const response = await api.get(
      `/projects/${selectedProjectId}/time-entries`
    );

    setTimeEntries(response.data.entries || response.data);

    await loadProjectStats(selectedProjectId);

  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Could not add time entry."
    );
  } finally {
    setCreatingTimeEntry(false);
  }
};

  const loadTimeEntries = async (projectId) => {
  if (!projectId) {
    setTimeEntries([]);
    return;
  }

  try {
    const response = await api.get(
      `/projects/${projectId}/time-entries`
    );

    setTimeEntries(response.data.entries || []);
  } catch (error) {
    setMessage("Could not load time entries.");
  }
};

  const uploadTaskFile = async (e) => {
  e.preventDefault();

  if (!selectedTaskId || !selectedFile || uploadingFile) return;

  setUploadingFile(true);

  try {
    const formData = new FormData();
    formData.append("file", selectedFile);

    await api.post(
      `/tasks/${selectedTaskId}/files`,
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );

    setSelectedFile(null);
    setMessage("File uploaded successfully!");

    const response = await api.get(
      `/tasks/${selectedTaskId}/files`
    );
    setTaskFiles(response.data);

  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Could not upload file."
    );
  } finally {
    setUploadingFile(false);
  }
};

  const loadTaskFiles = async (taskId) => {
  if (!taskId) {
    setTaskFiles([]);
    return;
  }

  try {
    const response = await api.get(`/tasks/${taskId}/files`);
    setTaskFiles(response.data);
  } catch (error) {
    setTaskFiles([]);
    setMessage(
      error.response?.data?.detail || "Could not load task files."
    );
  }
};

  const loadPortalTasks = async (projectId) => {
  try {
    const response = await api.get(
      `/portal/projects/${projectId}/tasks`
    );

    setPortalTasks((previous) => ({
      ...previous,
      [projectId]: response.data,
    }));

    setSelectedPortalProject(projectId);
  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Unable to load project tasks."
    );
  }
};

  const loadPortalComments = async (taskId) => {
  try {
    const response = await api.get(`/tasks/${taskId}/comments`);

    setPortalComments((previous) => ({
      ...previous,
      [taskId]: response.data,
    }));
  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Unable to load comments."
    );
  }
};

const createPortalComment = async (taskId) => {
  const content = commentInputs[taskId]?.trim();

  if (!content) return;

  try {
    await api.post(`/tasks/${taskId}/comments`, {
      content,
      is_internal: false,
    });

    setCommentInputs((previous) => ({
      ...previous,
      [taskId]: "",
    }));

    await loadPortalComments(taskId);
    setMessage("Comment added successfully!");
  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Unable to add comment."
    );
  }
};

  const loadPortalFiles = async (taskId) => {
  try {
    const response = await api.get(`/tasks/${taskId}/files`);

    setPortalFiles((previous) => ({
      ...previous,
      [taskId]: response.data,
    }));
  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Unable to load files."
    );
  }
};

const reviewPortalFile = async (fileId, taskId, approvalStatus) => {
  try {
    await api.patch(`/files/${fileId}/review`, {
      approval_status: approvalStatus,
      review_comments: fileReviewInputs[fileId] || "",
    });

    setMessage("File review submitted successfully!");
    await loadPortalFiles(taskId);
  } catch (error) {
    setMessage(
      error.response?.data?.detail || "Unable to submit file review."
    );
  }
};

  if (dashboardLoading) {
    return <div className="container"><h2>Loading AgencyDesk...</h2></div>;
  }

  if (user && isClientUser) {
  return (
    <div className="dashboard">
      <header className="topbar">
        <h1>AgencyDesk</h1>
        <div>
          <span>{user.username}</span>
          <button onClick={logout}>Logout</button>
        </div>
      </header>

      <main className="dashboard-content">
        <h2>Client Portal</h2>
        <p>Welcome, {user.username}!</p>

        <h3>Your Projects</h3>

        {portalProjects.length === 0 ? (
          <p>No projects assigned to you yet.</p>
        ) : (
          <div className="projects-grid">
            {portalProjects.map((project) => (
              <div className="project-card" key={project.id}>
                <h3>{project.name}</h3>
                <p>{project.description}</p>
                <p>Project ID: {project.id}</p>
                <button onClick={() => loadPortalTasks(project.id)}>
  View Tasks
</button>
              </div>
            ))}
          </div>
        )}
        {selectedPortalProject && (
  <section className="tasks-section">
    <h3>Project Tasks</h3>

    {(portalTasks[selectedPortalProject] || []).length === 0 ? (
      <p>No client-visible tasks available.</p>
    ) : (
      portalTasks[selectedPortalProject].map((task) => (
        <div className="task-card" key={task.id}>
          <h4>{task.title}</h4>
          <p>{task.description}</p>
          <p>Status: {task.status}</p>
          <p>Priority: {task.priority}</p>
          {task.due_date && <p>Due: {task.due_date}</p>}
          <button onClick={() => loadPortalComments(task.id)}>
  View Comments
</button>

<div className="comments-section">
  {(portalComments[task.id] || []).map((comment) => (
    <div key={comment.id} className="comment-item">
      <p>{comment.content}</p>
    </div>
  ))}

  <textarea
    placeholder="Write a comment..."
    value={commentInputs[task.id] || ""}
    onChange={(e) =>
      setCommentInputs((previous) => ({
        ...previous,
        [task.id]: e.target.value,
      }))
    }
  />

  <button onClick={() => createPortalComment(task.id)}>
    Add Comment
  </button>
</div>
<div className="client-files-section">
  <button onClick={() => loadPortalFiles(task.id)}>
    View Files
  </button>

  {(portalFiles[task.id] || []).map((file) => (
    <div key={file.id} className="file-item">
      <p><strong>{file.file_name}</strong></p>
      <p>Approval: {file.approval_status}</p>

      <textarea
        placeholder="Review comments..."
        value={fileReviewInputs[file.id] || ""}
        onChange={(e) =>
          setFileReviewInputs((previous) => ({
            ...previous,
            [file.id]: e.target.value,
          }))
        }
      />

      <button
        onClick={() =>
          reviewPortalFile(file.id, task.id, "approved")
        }
      >
        Approve
      </button>

      <button
        onClick={() =>
          reviewPortalFile(file.id, task.id, "changes_requested")
        }
      >
        Request Changes
      </button>
    </div>
  ))}
</div>
          
        </div>
      ))
    )}
  </section>
)}
      </main>
    </div>
  );
}

  if (user) {
    return (
      <div className="dashboard">
        <header className="topbar">
          <h1>AgencyDesk</h1>
          <div>
            <span>{user.username}</span>
            <button onClick={logout}>Logout</button>
          </div>
        </header>

        <main className="dashboard-content">
          <h2>Dashboard</h2>
          <p>Welcome back, {user.username}!</p>
          {message && (
  <p className="message">
    {message}
  </p>
)}

          <div className="stats">
            <div className="stat-card">
              <h3>Total Projects</h3>
              <h2>{projects.length}</h2>
            </div>

            <div className="stat-card">
              <h3>Agency ID</h3>
              <h2>{agencyId}</h2>
            </div>

            <div className="stat-card">
              <h3>Role</h3>
              <h2>Agency Admin</h2>
            </div>
          </div>

          {/* Projects Section */}
          <section className="projects-section">
            <h2>Your Projects</h2>

            {projects.length === 0 ? (
              <p>No projects found. Create your first project soon.</p>
            ) : (
              <div className="project-grid">
                {projects.map((project) => (
                  <div className="project-card" key={project.id}>
                    <h3>{project.name || project.title}</h3>
                    <p>{project.description || "No description"}</p>
                    <p>Project ID: {project.id}</p>
                  </div>
                ))}
              </div>
            )}
          </section>

          {/* Clients Section */}
          <section className="projects-section">
            <h2>Clients</h2>

            <form onSubmit={createClient}>
              <input
                type="text"
                placeholder="Enter client name"
                value={clientName}
                onChange={(e) => setClientName(e.target.value)}
                required
              />

              <button type="submit" disabled={creatingClient}>
  {creatingClient ? "Adding..." : "Add Client"}
</button>
            </form>

            {clients.length === 0 ? (
              <p>No clients found.</p>
            ) : (
              clients.map((client) => (
                <p key={client.id}>{client.name}</p>
              ))
            )}
          </section>

          {/* Create Project Section */}
          <section className="projects-section">
            <h2>Create Project</h2>

            <form onSubmit={createProject}>
              <input
                type="text"
                placeholder="Project Name"
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
                required
              />

              <input
                type="text"
                placeholder="Project Description"
                value={projectDescription}
                onChange={(e) => setProjectDescription(e.target.value)}
              />

              <select
                value={selectedClientId}
                onChange={(e) => setSelectedClientId(e.target.value)}
                required
              >
              <option value="">Select Client</option>

              {clients.map((client) => (
                <option key={client.id} value={client.id}>
                  {client.name}
                </option>
              ))}
              </select>

              <button type="submit" disabled={creatingProject}>
  {creatingProject ? "Creating..." : "Create Project"}
</button>
            </form>
          </section>
          
          {/* Create Task Section */}
          <section className="projects-section">
  <h2>Create Task</h2>

  <form onSubmit={createTask}>
    <select
      value={selectedProjectId}
      onChange={(e) => {
  const projectId = e.target.value;
  setSelectedProjectId(projectId);
  loadTasks(projectId);
   loadProjectStats(projectId);
   loadTimeEntries(projectId);
}}
      required
    >
      <option value="">Select Project</option>

      {projects.map((project) => (
        <option key={project.id} value={project.id}>
          {project.name || project.title}
        </option>
      ))}
    </select>

    <input
      type="text"
      placeholder="Task Title"
      value={taskTitle}
      onChange={(e) => setTaskTitle(e.target.value)}
      required
    />

    <textarea
      placeholder="Task Description"
      value={taskDescription}
      onChange={(e) => setTaskDescription(e.target.value)}
    />

    <select
      value={taskPriority}
      onChange={(e) => setTaskPriority(e.target.value)}
    >
      <option value="low">Low</option>
      <option value="medium">Medium</option>
      <option value="high">High</option>
    </select>

    <label>Due Date</label>
    <input
      type="date"
      value={taskDueDate}
      onChange={(e) => setTaskDueDate(e.target.value)}
    />

    <label>
      <input
        type="checkbox"
        checked={taskClientVisible}
        onChange={(e) => setTaskClientVisible(e.target.checked)}
      />
      Visible to client
    </label>

    <button type="submit" disabled={creatingTask || !selectedProjectId}>
      {creatingTask ? "Creating..." : "Create Task"}
    </button>
  </form>
  {projectStats && (
  <div className="stats">
    <div className="stat-card">
      <h3>Total Tasks</h3>
      <h2>{projectStats.total_tasks}</h2>
    </div>

    <div className="stat-card">
      <h3>To Do</h3>
      <h2>{projectStats.todo}</h2>
    </div>

    <div className="stat-card">
      <h3>In Progress</h3>
      <h2>{projectStats.in_progress}</h2>
    </div>

    <div className="stat-card">
      <h3>Completed</h3>
      <h2>{projectStats.done}</h2>
    </div>

    <div className="stat-card">
      <h3>Total Hours</h3>
      <h2>{projectStats.total_hours}</h2>
    </div>
  </div>
)}
  <h3>Existing Tasks</h3>

{tasks.length === 0 ? (
  <p>No tasks found for this project.</p>
) : (
  <div className="project-grid">
    {tasks.map((task) => (
      <div className="project-card" key={task.id}>
        <h3>{task.title}</h3>
        <p>{task.description || "No description"}</p>
        <label>Status:</label>

<select
  value={task.status}
  onChange={(e) =>
    updateTaskStatus(task.id, e.target.value)
  }
>
  <option value="todo">To Do</option>
  <option value="in_progress">In Progress</option>
  <option value="done">Done</option>
</select>
        <p>Priority: {task.priority}</p>
        <p>Due Date: {task.due_date || "Not set"}</p>
        <p>
          Client Visible: {task.is_client_visible ? "Yes" : "No"}
        </p>
      </div>
    ))}
  </div>
)}
</section>

    {/* Time Entry Section */}
    <section className="projects-section">
  <h2>Log Working Hours</h2>

  <form onSubmit={createTimeEntry}>
    <select
      value={selectedTaskId}
      onChange={(e) => setSelectedTaskId(e.target.value)}
      required
    >
      <option value="">Select Task</option>

      {tasks.map((task) => (
        <option key={task.id} value={task.id}>
          {task.title}
        </option>
      ))}
    </select>

    <input
      type="number"
      placeholder="Hours worked"
      min="0.1"
      step="0.1"
      value={timeHours}
      onChange={(e) => setTimeHours(e.target.value)}
      required
    />

    <textarea
      placeholder="Work description (optional)"
      value={timeDescription}
      onChange={(e) => setTimeDescription(e.target.value)}
    />

    <button
      type="submit"
      disabled={creatingTimeEntry || !selectedTaskId}
    >
      {creatingTimeEntry ? "Saving..." : "Log Time"}
    </button>
  </form>
  <h3>Recorded Time Entries</h3>

{timeEntries.length === 0 ? (
  <p>No time entries recorded yet.</p>
) : (
  timeEntries.map((entry) => (
    <div className="project-card" key={entry.id}>
      <p>Hours: {entry.hours}</p>
      <p>Description: {entry.description || "No description"}</p>
      <p>Task ID: {entry.task_id}</p>
    </div>
  ))
)}
</section>

          {/* Upload Task File Section */}
  <section className="projects-section">
  <h2>Upload Task File</h2>

  <form onSubmit={uploadTaskFile}>
    <select
      value={selectedTaskId}
      onChange={(e) => {
  const taskId = e.target.value;
  setSelectedTaskId(taskId);
  loadTaskFiles(taskId);
}}
      required
    >
      <option value="">Select Task</option>

      {tasks.map((task) => (
        <option key={task.id} value={task.id}>
          {task.title}
        </option>
      ))}
    </select>

    <input
      type="file"
      onChange={(e) => setSelectedFile(e.target.files[0])}
      required
    />

    <button
      type="submit"
      disabled={uploadingFile || !selectedTaskId || !selectedFile}
    >
      {uploadingFile ? "Uploading..." : "Upload File"}
    </button>
  </form>
  <div className="task-files">
  <h3>Uploaded Files</h3>

  {taskFiles.length === 0 ? (
    <p>No files uploaded yet.</p>
  ) : (
    taskFiles.map((file) => (
      <div key={file.id} className="file-item">
        <p><strong>{file.file_name}</strong></p>
        <p>Approval: {file.approval_status}</p>

        {file.review_comments && (
          <p>Review: {file.review_comments}</p>
        )}
      </div>
    ))
  )}
</div>
</section>



        </main>
      </div>
    );
  }



  

  return (
    <div className="container">
      <div className="auth-card">
        <h1>AgencyDesk</h1>
        <p className="subtitle">Project and Task Management Platform</p>
        <h2>{isRegister ? "Create Account" : "Welcome Back"}</h2>

        <form onSubmit={handleSubmit}>
          {isRegister && (
            <>
              <input name="username" placeholder="Full Name"
                value={form.username} onChange={handleChange} required />
              <input name="agency_name" placeholder="Agency Name"
                value={form.agency_name} onChange={handleChange} required />
            </>
          )}

          <input type="email" name="email" placeholder="Email Address"
            value={form.email} onChange={handleChange} required />

          <input type="password" name="password" placeholder="Password"
            value={form.password} onChange={handleChange} required />

          <button type="submit" disabled={loading}>
            {loading ? "Please wait..." : isRegister ? "Register" : "Login"}
          </button>
        </form>

        {message && <p className="message">{message}</p>}

        <p className="toggle">
          {isRegister ? "Already have an account?" : "Don't have an account?"}
          <span onClick={() => {
            setIsRegister(!isRegister);
            setMessage("");
          }}>
            {isRegister ? " Login" : " Register"}
          </span>
        </p>
      </div>
    </div>
  );
}

export default App;
