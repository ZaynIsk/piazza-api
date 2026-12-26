# Date: 1 Dec 2026
    Set up the repo, copied in my week 4 auth API and added .gitignore

# Date: Daytime Session - 2 December 2026
    Created the Post, PostTopic, Reaction and Comment models; created the post endpoint nad post response helper with a Live&Expired status 
Dealt with SQLite dropping timezones

# Date: Nightime Session - 2 December 2026
    Finished the Piazza app requirements: including endoints for expiry, reactions, most active post, etc. Perfomed tests along tbe way, ensuring the correct status code / response is recieved
    Used a mixture of Google searching and Claude for debugging and explanations. 


# Date: 3 December 2026
    Set up tests (isolated database + authentication tests)


# Date: 8/9 December 2026
    Added some notation to files 
    Set up fake clock and scenario helpers 
    Conducted test scenarios TC01-TC20

# Date: 16 December 2026 
    Built image on VM 
    Pushed v1 of piaza-api onto Docker Hub
    Tested replacing the containter with successful data persistance


# Date: 17 December 2026 
    Wrote the Kubernetes manifests
        Adapted from Week 7 lab
    Created the GKE structure

# Date: 22 December 2026 
    Fixed PVC ; Kubernetes units are case-sensitive
    Added unit tests calling post_to_dict directly with fake posts 
    14 tests passing in total (Including TC1-TC20)


# Date: 23 December 2026 
    Connected Cloud Shell to the pizaa-gke cluster
    Created piazza-secret by command 
    Deployed the Kubernetes PVC, Recreate Deployment and LoadBalancer
    Changed the home message to v2
    Conducted the Pod replacement test after deleting a running Pod 


# Date: 26 December 2026 
    Cleaned up the README, added comments. 
