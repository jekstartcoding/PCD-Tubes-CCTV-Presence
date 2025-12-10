/**
 * People Management V2
 * Handles CRUD operations for people and their photos
 */

// Global variables
let allPeople = [];
let currentPerson = null;
let selectedPhotos = [];
let buildEncodingsInterval = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('[People V2] Initializing...');
    
    // Load people
    loadPeople();
    
    // Setup search listener
    document.getElementById('searchBox').addEventListener('input', filterPeople);
});

/**
 * Load all people from API
 */
async function loadPeople() {
    try {
        const response = await fetch('/api/v2/people/list');
        const result = await response.json();
        
        if (result.success && result.data) {
            allPeople = result.data;
            displayPeople(allPeople);
            updateTotalCount(allPeople.length);
            console.log(`[People] Loaded ${allPeople.length} people`);
        } else {
            showError('Failed to load people: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('[People] Error loading people:', error);
        showError('Failed to load people. Please check your connection.');
    }
}

/**
 * Display people in grid
 */
function displayPeople(people) {
    const container = document.getElementById('peopleContainer');
    
    if (people.length === 0) {
        container.innerHTML = `
            <div class="col-12">
                <div class="empty-state">
                    <i class="fas fa-users"></i>
                    <p>No people registered yet</p>
                    <button class="btn btn-primary mt-3" onclick="showAddPersonModal()">
                        <i class="fas fa-user-plus me-2"></i>
                        Add First Person
                    </button>
                </div>
            </div>
        `;
        return;
    }
    
    container.innerHTML = '';
    
    // Add "Add Person" card
    const addCol = document.createElement('div');
    addCol.className = 'col-md-6 col-lg-4 col-xl-3 mb-4';
    addCol.innerHTML = `
        <div class="add-person-card" onclick="showAddPersonModal()">
            <i class="fas fa-user-plus"></i>
            <p>Add New Person</p>
        </div>
    `;
    container.appendChild(addCol);
    
    // Add person cards
    people.forEach(person => {
        const col = document.createElement('div');
        col.className = 'col-md-6 col-lg-4 col-xl-3 mb-4';
        
        // Get initials for avatar
        const initials = getInitials(person.display_name);
        
        // Get first photo if available
        const avatarContent = person.photo_count > 0 && person.photos && person.photos.length > 0
            ? `<img src="${person.photos[0]}" alt="${person.display_name}" />`
            : initials;
        
        col.innerHTML = `
            <div class="person-card" onclick="showPersonDetail('${person.folder_name}')">
                <div class="person-avatar">
                    ${avatarContent}
                </div>
                <div class="person-name">${person.display_name}</div>
                <div class="person-stats">
                    <i class="fas fa-images me-1"></i>
                    ${person.photo_count} photo${person.photo_count !== 1 ? 's' : ''}
                </div>
                <div class="person-actions" onclick="event.stopPropagation()">
                    <button class="btn btn-sm btn-primary" onclick="showPersonDetail('${person.folder_name}')">
                        <i class="fas fa-eye"></i> View
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="confirmDeletePerson('${person.folder_name}', '${person.display_name}')">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            </div>
        `;
        
        container.appendChild(col);
    });
}

/**
 * Get initials from name
 */
function getInitials(name) {
    const parts = name.split(' ');
    if (parts.length >= 2) {
        return parts[0][0].toUpperCase() + parts[parts.length - 1][0].toUpperCase();
    }
    return name.substring(0, 2).toUpperCase();
}

/**
 * Filter people based on search input
 */
function filterPeople() {
    const searchTerm = document.getElementById('searchBox').value.toLowerCase();
    
    if (!searchTerm) {
        displayPeople(allPeople);
        return;
    }
    
    const filtered = allPeople.filter(person => 
        person.display_name.toLowerCase().includes(searchTerm) ||
        person.folder_name.toLowerCase().includes(searchTerm)
    );
    
    displayPeople(filtered);
}

/**
 * Update total count badge
 */
function updateTotalCount(count) {
    document.getElementById('totalPeople').textContent = count;
}

/**
 * Show add person modal
 */
function showAddPersonModal() {
    // Reset form
    document.getElementById('addPersonForm').reset();
    document.getElementById('photoPreviewContainer').innerHTML = '';
    selectedPhotos = [];
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('addPersonModal'));
    modal.show();
}

/**
 * Preview person photos before upload
 */
function previewPersonPhotos() {
    const input = document.getElementById('personPhotos');
    const container = document.getElementById('photoPreviewContainer');
    
    selectedPhotos = Array.from(input.files);
    container.innerHTML = '';
    
    if (selectedPhotos.length === 0) {
        return;
    }
    
    selectedPhotos.forEach((file, index) => {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            const photoDiv = document.createElement('div');
            photoDiv.className = 'photo-item';
            photoDiv.innerHTML = `
                <img src="${e.target.result}" alt="Preview ${index + 1}" />
                <button class="photo-delete-btn" onclick="removeSelectedPhoto(${index})">
                    <i class="fas fa-times"></i>
                </button>
            `;
            container.appendChild(photoDiv);
        };
        
        reader.readAsDataURL(file);
    });
}

/**
 * Remove photo from selection
 */
function removeSelectedPhoto(index) {
    selectedPhotos.splice(index, 1);
    
    // Update file input
    const dataTransfer = new DataTransfer();
    selectedPhotos.forEach(file => dataTransfer.items.add(file));
    document.getElementById('personPhotos').files = dataTransfer.files;
    
    // Re-preview
    previewPersonPhotos();
}

/**
 * Add new person
 */
async function addPerson() {
    const personName = document.getElementById('personName').value.trim();
    const photos = document.getElementById('personPhotos').files;
    
    // Validate
    if (!personName) {
        alert('Please enter a person name');
        return;
    }
    
    if (photos.length === 0) {
        alert('Please upload at least one photo');
        return;
    }
    
    // Prepare form data
    const formData = new FormData();
    formData.append('person_name', personName);
    
    for (let i = 0; i < photos.length; i++) {
        formData.append('photos', photos[i]);
    }
    
    try {
        // Show loading
        const modal = bootstrap.Modal.getInstance(document.getElementById('addPersonModal'));
        modal.hide();
        showLoading('Adding person...');
        
        const response = await fetch('/api/v2/people/add', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            hideLoading();
            showSuccess(`${personName} added successfully with ${photos.length} photo(s)`);
            
            // Reload people
            await loadPeople();
            
            // Ask to rebuild encodings
            if (confirm('Person added. Do you want to rebuild face encodings now?')) {
                showBuildEncodingsModal();
            }
        } else {
            hideLoading();
            showError('Failed to add person: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        hideLoading();
        console.error('[People] Error adding person:', error);
        showError('Failed to add person. Please try again.');
    }
}

/**
 * Show person detail modal
 */
async function showPersonDetail(folderName) {
    currentPerson = folderName;
    
    // Find person data
    const person = allPeople.find(p => p.folder_name === folderName);
    
    if (!person) {
        showError('Person not found');
        return;
    }
    
    // Update modal content
    document.getElementById('modalPersonName').textContent = person.display_name;
    
    const initials = getInitials(person.display_name);
    const avatarDiv = document.getElementById('modalPersonAvatar');
    
    if (person.photo_count > 0 && person.photos && person.photos.length > 0) {
        avatarDiv.innerHTML = `<img src="${person.photos[0]}" alt="${person.display_name}" />`;
    } else {
        avatarDiv.textContent = initials;
    }
    
    document.getElementById('modalTotalPhotos').textContent = person.photo_count;
    document.getElementById('modalLastCheckin').textContent = person.last_seen || 'Never';
    document.getElementById('modalCheckinsCount').textContent = person.total_checkins || 0;
    
    // Load photos
    await loadPersonPhotos(folderName);
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('personDetailModal'));
    modal.show();
}

/**
 * Load person photos
 */
async function loadPersonPhotos(folderName) {
    const container = document.getElementById('modalPhotoGallery');
    
    try {
        const response = await fetch(`/api/v2/people/${folderName}/photos`);
        const result = await response.json();
        
        if (result.success && result.data) {
            container.innerHTML = '';
            
            // Add "Add Photo" button
            const addPhotoDiv = document.createElement('div');
            addPhotoDiv.className = 'add-photo-item photo-item';
            addPhotoDiv.onclick = showAddPhotoModal;
            addPhotoDiv.innerHTML = `
                <i class="fas fa-plus"></i>
                <span>Add Photo</span>
            `;
            container.appendChild(addPhotoDiv);
            
            // Add existing photos
            result.data.forEach(photo => {
                const photoDiv = document.createElement('div');
                photoDiv.className = 'photo-item';
                
                const img = document.createElement('img');
                img.src = photo.url;
                img.alt = photo.filename;
                img.style.cursor = 'pointer';
                img.onclick = function() { viewPhoto(photo.url); };
                
                const deleteBtn = document.createElement('button');
                deleteBtn.className = 'photo-delete-btn';
                deleteBtn.innerHTML = '<i class="fas fa-times"></i>';
                deleteBtn.onclick = function(e) { 
                    e.stopPropagation(); 
                    deletePhoto(folderName, photo.filename); 
                };
                
                photoDiv.appendChild(img);
                photoDiv.appendChild(deleteBtn);
                container.appendChild(photoDiv);
            });
            
            console.log(`[People] Loaded ${result.data.length} photos for ${folderName}`);
        } else {
            container.innerHTML = '<p class="text-muted">No photos found</p>';
        }
    } catch (error) {
        console.error('[People] Error loading photos:', error);
        container.innerHTML = '<p class="text-danger">Failed to load photos</p>';
    }
}

/**
 * View photo in modal
 */
function viewPhoto(url) {
    document.getElementById('photoViewImage').src = url;
    const modal = new bootstrap.Modal(document.getElementById('photoViewModal'));
    modal.show();
}

/**
 * Show add photo modal
 */
function showAddPhotoModal() {
    if (!currentPerson) {
        showError('No person selected');
        return;
    }
    
    // Find person
    const person = allPeople.find(p => p.folder_name === currentPerson);
    
    if (!person) {
        showError('Person not found');
        return;
    }
    
    // Reset form
    document.getElementById('newPhotos').value = '';
    document.getElementById('newPhotoPreviewContainer').innerHTML = '';
    document.getElementById('addPhotoPersonName').textContent = person.display_name;
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('addPhotoModal'));
    modal.show();
}

/**
 * Preview new photos
 */
function previewNewPhotos() {
    const input = document.getElementById('newPhotos');
    const container = document.getElementById('newPhotoPreviewContainer');
    
    const files = Array.from(input.files);
    container.innerHTML = '';
    
    if (files.length === 0) {
        return;
    }
    
    files.forEach((file, index) => {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            const photoDiv = document.createElement('div');
            photoDiv.className = 'photo-item';
            photoDiv.innerHTML = `<img src="${e.target.result}" alt="Preview ${index + 1}" />`;
            container.appendChild(photoDiv);
        };
        
        reader.readAsDataURL(file);
    });
}

/**
 * Upload new photos to person
 */
async function uploadNewPhotos() {
    const photos = document.getElementById('newPhotos').files;
    
    if (photos.length === 0) {
        alert('Please select photos to upload');
        return;
    }
    
    if (!currentPerson) {
        showError('No person selected');
        return;
    }
    
    // Prepare form data
    const formData = new FormData();
    
    for (let i = 0; i < photos.length; i++) {
        formData.append('photos', photos[i]);
    }
    
    try {
        // Hide modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('addPhotoModal'));
        modal.hide();
        
        showLoading('Uploading photos...');
        
        const response = await fetch(`/api/v2/people/${currentPerson}/photos/add`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        hideLoading();
        
        if (result.success) {
            showSuccess(`${photos.length} photo(s) uploaded successfully`);
            
            // Reload photos
            await loadPersonPhotos(currentPerson);
            
            // Reload people list
            await loadPeople();
            
            // Ask to rebuild encodings
            if (confirm('Photos uploaded. Do you want to rebuild face encodings now?')) {
                showBuildEncodingsModal();
            }
        } else {
            showError('Failed to upload photos: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        hideLoading();
        console.error('[People] Error uploading photos:', error);
        showError('Failed to upload photos. Please try again.');
    }
}

/**
 * Delete photo
 */
async function deletePhoto(folderName, photoName) {
    if (!confirm(`Delete photo ${photoName}?`)) {
        return;
    }
    
    try {
        showLoading('Deleting photo...');
        
        const response = await fetch(`/api/v2/people/${folderName}/photos/${photoName}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        hideLoading();
        
        if (result.success) {
            showSuccess('Photo deleted successfully');
            
            // Reload photos
            await loadPersonPhotos(folderName);
            
            // Reload people list
            await loadPeople();
            
            // Ask to rebuild encodings
            if (confirm('Photo deleted. Do you want to rebuild face encodings now?')) {
                showBuildEncodingsModal();
            }
        } else {
            showError('Failed to delete photo: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        hideLoading();
        console.error('[People] Error deleting photo:', error);
        showError('Failed to delete photo. Please try again.');
    }
}

/**
 * Confirm delete person
 */
function confirmDeletePerson(folderName, displayName) {
    currentPerson = folderName;
    
    if (confirm(`Are you sure you want to delete ${displayName}?\n\nThis will remove all their photos and cannot be undone.`)) {
        deletePerson();
    }
}

/**
 * Delete person
 */
async function deletePerson() {
    if (!currentPerson) {
        showError('No person selected');
        return;
    }
    
    try {
        // Close detail modal if open
        const detailModal = bootstrap.Modal.getInstance(document.getElementById('personDetailModal'));
        if (detailModal) {
            detailModal.hide();
        }
        
        showLoading('Deleting person...');
        
        const response = await fetch(`/api/v2/people/${currentPerson}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        hideLoading();
        
        if (result.success) {
            showSuccess('Person deleted successfully');
            
            // Reload people
            await loadPeople();
            
            currentPerson = null;
            
            // Ask to rebuild encodings
            if (confirm('Person deleted. Do you want to rebuild face encodings now?')) {
                showBuildEncodingsModal();
            }
        } else {
            showError('Failed to delete person: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        hideLoading();
        console.error('[People] Error deleting person:', error);
        showError('Failed to delete person. Please try again.');
    }
}

/**
 * Show build encodings modal
 */
function showBuildEncodingsModal() {
    const modal = new bootstrap.Modal(document.getElementById('buildEncodingsModal'));
    modal.show();
}

/**
 * Build face encodings
 */
async function buildEncodings() {
    try {
        // Hide confirmation modal
        const confirmModal = bootstrap.Modal.getInstance(document.getElementById('buildEncodingsModal'));
        confirmModal.hide();
        
        // Show progress card
        document.getElementById('buildEncodingsCard').style.display = 'block';
        document.getElementById('buildProgress').style.width = '0%';
        document.getElementById('buildProgress').textContent = '0%';
        document.getElementById('buildStatus').textContent = 'Starting build process...';
        
        const response = await fetch('/api/v2/build-encodings', {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Simulate progress (since we don't have real-time progress yet)
            let progress = 0;
            buildEncodingsInterval = setInterval(() => {
                progress += 10;
                
                if (progress > 90) {
                    progress = 90;
                }
                
                updateBuildProgress(progress, 'Processing faces...');
                
            }, 500);
            
            // Wait a bit then check completion
            setTimeout(() => {
                completeBuildEncodings(result);
            }, 5000);
        } else {
            showError('Failed to build encodings: ' + (result.error || 'Unknown error'));
            document.getElementById('buildEncodingsCard').style.display = 'none';
        }
    } catch (error) {
        console.error('[People] Error building encodings:', error);
        showError('Failed to build encodings. Please try again.');
        document.getElementById('buildEncodingsCard').style.display = 'none';
    }
}

/**
 * Complete build encodings
 */
function completeBuildEncodings(result) {
    if (buildEncodingsInterval) {
        clearInterval(buildEncodingsInterval);
        buildEncodingsInterval = null;
    }
    
    updateBuildProgress(100, result.message || 'Build complete!');
    
    setTimeout(() => {
        document.getElementById('buildEncodingsCard').style.display = 'none';
        showSuccess('Face encodings rebuilt successfully!');
    }, 2000);
}

/**
 * Update build progress
 */
function updateBuildProgress(percent, status) {
    document.getElementById('buildProgress').style.width = percent + '%';
    document.getElementById('buildProgress').textContent = Math.round(percent) + '%';
    document.getElementById('buildStatus').textContent = status;
}

/**
 * Cancel build encodings
 */
function cancelBuildEncodings() {
    if (buildEncodingsInterval) {
        clearInterval(buildEncodingsInterval);
        buildEncodingsInterval = null;
    }
    
    document.getElementById('buildEncodingsCard').style.display = 'none';
    showError('Build cancelled');
}

/**
 * Show loading overlay
 */
function showLoading(message) {
    const container = document.getElementById('peopleContainer');
    container.innerHTML = `
        <div class="col-12">
            <div class="loading">
                <i class="fas fa-spinner"></i>
                <p class="mt-3">${message}</p>
            </div>
        </div>
    `;
}

/**
 * Hide loading
 */
function hideLoading() {
    displayPeople(allPeople);
}

/**
 * Show success message
 */
function showSuccess(message) {
    alert('✓ ' + message);
}

/**
 * Show error message
 */
function showError(message) {
    alert('✗ ' + message);
}
