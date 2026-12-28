"""Archive only the original derived meshes. Weld near-identical vertices before Blender import."""
from align import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def clean(v,f):
    pairs=cKDTree(v).query_pairs(.00084,output_type='ndarray')
    graph=coo_matrix((np.ones(len(pairs)),pairs.T),shape=(len(v),len(v)))
    k,idx=connected_components(graph,directed=False)
    v=v[np.unique(idx,return_index=True)[1]]
    f=idx[f];f=f[np.all(np.diff(np.sort(f,1),axis=1)>0,axis=1)]
    for _ in range(4):
        _,inv,n=np.unique(np.sort(f,axis=1),axis=0,return_inverse=True,return_counts=True)
        f=f[n[inv]==1]
        e,c=np.unique(np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
        if np.all(c==2):break
        for a,b1 in e[c>2]:
            assert np.linalg.norm(v[a]-v[b1])<.032
            v[a]=(v[a]+v[b1])*.5
            f[f==b1]=a
        f=f[np.all(np.diff(np.sort(f,1),axis=1)>0,axis=1)]
    assert np.all(c==2)
    ids,idx=np.unique(f.flatten(),return_inverse=True)
    v=v[ids];f=idx.reshape((-1,3))
    p,a,c=v[f].transpose(1,0,2)
    assert np.linalg.norm(np.cross(a-p,c-p),axis=1).min()>1e-9
    return v,f.astype("i")
